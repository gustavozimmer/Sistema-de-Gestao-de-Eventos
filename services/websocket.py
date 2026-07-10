from fastapi import WebSocket

class ConnectionManager():
    def __init__(self):
        self.active_connections = []

    async def connection(self, websocket: WebSocket):
        self.active_connections.append(await websocket.accept())
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove()

    async def broadcost(self, message: str):   
        for connection in self.active_connections:
            connection.send_text(message)

manager = ConnectionManager()