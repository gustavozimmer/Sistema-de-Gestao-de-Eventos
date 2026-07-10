from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from app.api.users import user_router
from app.api.auth import auth_router
from app.api.events import event_router
from app.api.rooms import room_router
from app.api.dashboard import dashboard_router
from app.middleware.log_middleware import LogRequestsMiddleware
from app.services.websocket import manager

app = FastAPI()

app.add_middleware(LogRequestsMiddleware)

app.include_router(user_router)
app.include_router(auth_router)
app.include_router(event_router)
app.include_router(room_router)
app.include_router(dashboard_router)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connection(websocket)
    try:
        while True:
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)