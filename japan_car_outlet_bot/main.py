"""
Japan Car Outlet — Facebook Messenger AI Sales Bot
FastAPI webhook server.

Start:
    uvicorn main:app --host 0.0.0.0 --port 8000
"""
import asyncio
import json
from collections import defaultdict
from typing import Any

from fastapi import FastAPI, Request, HTTPException, BackgroundTasks
from fastapi.responses import PlainTextResponse
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage

import config
from agent.graph import process_message
from messenger.client import send_text_message, send_typing_indicator

app = FastAPI(title="Japan Car Outlet AI Sales Bot", version="1.0.0")


class ConversationSession:
    def __init__(self):
        self.history: list[BaseMessage] = []
        self.stage: str = "greeting"
        self.client_name: str = ""
        self.lead_data: dict = {}
        self.turn_count: int = 0

    def add_human(self, text: str):
        self.history.append(HumanMessage(content=text))

    def add_ai(self, text: str):
        self.history.append(AIMessage(content=text))

    def trim_history(self, max_turns: int = 20):
        if len(self.history) > max_turns * 2:
            self.history = self.history[-(max_turns * 2):]


_sessions: dict[str, ConversationSession] = defaultdict(ConversationSession)
_locks: dict[str, asyncio.Lock] = defaultdict(asyncio.Lock)


@app.get("/webhook")
async def verify_webhook(request: Request):
    params = dict(request.query_params)
    mode = params.get("hub.mode")
    token = params.get("hub.verify_token")
    challenge = params.get("hub.challenge")
    if mode == "subscribe" and token == config.META_VERIFY_TOKEN:
        return PlainTextResponse(content=challenge, status_code=200)
    raise HTTPException(status_code=403, detail="Verification failed")


@app.post("/webhook")
async def receive_message(request: Request, background_tasks: BackgroundTasks):
    body: dict[str, Any] = await request.json()
    if body.get("object") != "page":
        return {"status": "ignored"}
    for entry in body.get("entry", []):
        for event in entry.get("messaging", []):
            sender_id = event.get("sender", {}).get("id")
            if not sender_id:
                continue
            message = event.get("message", {})
            if message.get("text"):
                text = message["text"].strip()
                if text:
                    background_tasks.add_task(handle_incoming_message, sender_id, text)
    return {"status": "ok"}


async def handle_incoming_message(sender_id: str, text: str):
    async with _locks[sender_id]:
        session = _sessions[sender_id]
        session.turn_count += 1
        await send_typing_indicator(sender_id)
        try:
            reply, new_stage, client_name, lead_data = await asyncio.get_event_loop().run_in_executor(
                None, process_message, text, session.history.copy(),
                session.stage, session.client_name, session.lead_data.copy(),
            )
            session.add_human(text)
            session.add_ai(reply)
            session.stage = new_stage
            if client_name:
                session.client_name = client_name
            if lead_data:
                session.lead_data.update(lead_data)
            session.trim_history()
            await send_text_message(sender_id, reply)
        except Exception as e:
            print(f"[{sender_id}] Error: {e}")
            await send_text_message(sender_id, f"Sorry, technical issue. Please call us: {config.DEALER_PHONE}")


@app.get("/health")
async def health():
    return {"status": "ok", "dealer": config.DEALER_NAME, "model": config.LLM_MODEL}
