import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict

router = APIRouter(prefix="/ws", tags=['Websocket'])

# Активные WebSocket-подключения: {user_id: websocket}
active_connections: Dict[int, WebSocket] = {}

# WebSocket: установка соединения
@router.websocket("/{user_id}/")
async def websocket_endpoint(user_id: int, websocket: WebSocket):
    # принимаем WebSocket-соединение
    await websocket.accept()
    # сохраняем активное соединение для пользователя
    active_connections[user_id] = websocket
    try:
        while True:
            # просто поддерживаем соединение активным (1 секунда паузы)
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        # удаляем пользователя из активных соединений при отключении
        active_connections.pop(user_id, None)

# функция для отправки сообщения соединённому пользователю
async def notify_user(user_id: int, message: dict):
    # если он подключен
    if user_id in active_connections:
        websocket = active_connections[user_id]
        # отправляем сообщение в формате JSON
        await websocket.send_json(message)

