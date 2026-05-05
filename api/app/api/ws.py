from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter(tags=["sync"])
clients: list[WebSocket] = []

@router.websocket("/ws/updates")
async def ws_updates(ws: WebSocket):
    await ws.accept()
    clients.append(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        clients.remove(ws)

async def broadcast_update(message: str):
    for ws in list(clients):
        try:
            await ws.send_text(message)
        except Exception:
            clients.remove(ws)
