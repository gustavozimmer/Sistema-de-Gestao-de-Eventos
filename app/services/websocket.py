from fastapi import WebSocket

class ConnectionManager():
    def __init__(self):
        self.active_connections = []

    async def connection(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove()

    async def broadcost(self, message: str):   
        for connection in self.active_connections:
           await connection.send_text(message)

manager = ConnectionManager()