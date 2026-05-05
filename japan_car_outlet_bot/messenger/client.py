import httpx
from config import META_PAGE_ACCESS_TOKEN

GRAPH_API_URL = "https://graph.facebook.com/v19.0/me/messages"


async def send_text_message(recipient_id: str, text: str) -> bool:
    chunks = _split_message(text)
    async with httpx.AsyncClient(timeout=10.0) as client:
        for chunk in chunks:
            await client.post(
                GRAPH_API_URL,
                params={"access_token": META_PAGE_ACCESS_TOKEN},
                json={"recipient": {"id": recipient_id}, "message": {"text": chunk}, "messaging_type": "RESPONSE"},
            )
    return True


async def send_typing_indicator(recipient_id: str) -> None:
    async with httpx.AsyncClient(timeout=5.0) as client:
        await client.post(
            GRAPH_API_URL,
            params={"access_token": META_PAGE_ACCESS_TOKEN},
            json={"recipient": {"id": recipient_id}, "sender_action": "typing_on"},
        )


def _split_message(text: str, max_length: int = 1900) -> list:
    if len(text) <= max_length:
        return [text]
    chunks = []
    while text:
        if len(text) <= max_length:
            chunks.append(text)
            break
        split_at = text.rfind("\n", 0, max_length)
        if split_at == -1:
            split_at = text.rfind(" ", 0, max_length)
        if split_at == -1:
            split_at = max_length
        chunks.append(text[:split_at].strip())
        text = text[split_at:].strip()
    return chunks
