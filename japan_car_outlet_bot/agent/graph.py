from __future__ import annotations
import json
from typing import Annotated, TypedDict, Literal
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from agent.tools import ALL_TOOLS
from agent.prompts import get_system_prompt
import config


class SalesState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    stage: str
    client_name: str
    lead_data: dict


llm = ChatGoogleGenerativeAI(
    model=config.LLM_MODEL,
    temperature=config.LLM_TEMPERATURE,
    google_api_key=config.GOOGLE_API_KEY,
)
llm_with_tools = llm.bind_tools(ALL_TOOLS)


def agent_node(state: SalesState) -> dict:
    stage = state.get("stage", "greeting")
    system_prompt = get_system_prompt(stage)
    lead_context = ""
    if state.get("lead_data"):
        lead_context = f"\n\nKnown customer info: {json.dumps(state['lead_data'])}"
    if state.get("client_name"):
        lead_context += f"\nCustomer name: {state['client_name']}"
    messages = [SystemMessage(content=system_prompt + lead_context)] + state["messages"]
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}


def stage_detector_node(state: SalesState) -> dict:
    current_stage = state.get("stage", "greeting")
    messages_text = "\n".join([
        f"{'Customer' if isinstance(m, HumanMessage) else 'Agent'}: {m.content}"
        for m in state["messages"][-6:]
        if hasattr(m, 'content') and isinstance(m.content, str)
    ])
    stage_prompt = f"""Analyse this car sales conversation.
Current stage: {current_stage}

Conversation:
{messages_text}

Reply ONLY in JSON (no markdown):
{{"stage": "greeting|qualification|needs_analysis|presentation|auction_inquiry|objection_handling|closing|post_sale",
"client_name": "name or empty string",
"lead_data": {{"budget": "", "car_type": "", "preferences": ""}}}}"""
    try:
        detector_llm = ChatGoogleGenerativeAI(
            model=config.LLM_FAST_MODEL,
            temperature=0,
            google_api_key=config.GOOGLE_API_KEY,
        )
        result = detector_llm.invoke([HumanMessage(content=stage_prompt)])
        data = json.loads(result.content.strip())
        updates = {}
        if data.get("stage"):
            updates["stage"] = data["stage"]
        if data.get("client_name") and data["client_name"] not in ("", "unknown"):
            updates["client_name"] = data["client_name"]
        if data.get("lead_data"):
            merged = {**state.get("lead_data", {}), **{k: v for k, v in data["lead_data"].items() if v and v != "..."}}
            updates["lead_data"] = merged
        return updates
    except Exception:
        return {}


def should_continue(state: SalesState) -> Literal["tools", "detect_stage"]:
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    return "detect_stage"


tool_node = ToolNode(ALL_TOOLS)
builder = StateGraph(SalesState)
builder.add_node("agent", agent_node)
builder.add_node("tools", tool_node)
builder.add_node("detect_stage", stage_detector_node)
builder.set_entry_point("agent")
builder.add_conditional_edges("agent", should_continue, {"tools": "tools", "detect_stage": "detect_stage"})
builder.add_edge("tools", "agent")
builder.add_edge("detect_stage", END)
sales_graph = builder.compile()


def process_message(user_message, history, stage="greeting", client_name="", lead_data=None):
    state = SalesState(
        messages=history + [HumanMessage(content=user_message)],
        stage=stage,
        client_name=client_name,
        lead_data=lead_data or {},
    )
    result = sales_graph.invoke(state)
    reply = ""
    for msg in reversed(result["messages"]):
        if isinstance(msg, AIMessage) and isinstance(msg.content, str) and msg.content.strip():
            reply = msg.content.strip()
            break
    return reply, result.get("stage", stage), result.get("client_name", client_name), result.get("lead_data", lead_data or {})
