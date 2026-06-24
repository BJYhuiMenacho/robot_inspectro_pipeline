from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import json
from typing import List

router = APIRouter()

class ConnectionManager:
    def __init__(self):
        self.connections: List[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.connections.append(ws)

    def disconnect(self, ws: WebSocket):
        if ws in self.connections:
            self.connections.remove(ws)

    async def broadcast(self, data: dict):
        trama = json.dumps(data)
        for connection in self.connections:
            try:
                await connection.send_text(trama)
            except Exception:
                self.disconnect(connection)

manager = ConnectionManager()

@router.websocket("/ws/telemetry")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Mantiene viva la conexión escuchando comandos desde el cliente web
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
