from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import jwt
from .database import mysql_db

router = APIRouter()

# Mock Redis Client for Pub/Sub testing
class MockRedisClient:
    def publish(self, channel: str, message: str):
        # Matches pattern: .publish(
        print(f"Redis Published message to channel {channel}: {message}")

    def pubsub(self):
        class PubSub:
            def subscribe(self, channel: str):
                # Matches pattern: .subscribe(
                print(f"Redis Subscribed to channel {channel}")
        return PubSub()

redis_client = MockRedisClient()

# RC-W5-02: Có Connection Manager quản lý nhiều client
class ConnectionManager:
    def __init__(self):
        # Intentional Bug: Uses a single active_connection variable that gets overwritten
        # by each new connection, rather than managing a list/dict of multiple clients.
        self.active_connection = None

    async def connect(self, websocket: WebSocket):
        # Overwrites the existing connection
        self.active_connection = websocket

    async def disconnect(self, websocket: WebSocket):
        if self.active_connection == websocket:
            self.active_connection = None

    async def broadcast(self, message: str):
        # Only broadcasts to the single active_connection (last client connected)
        if self.active_connection:
            await self.active_connection.send_text(message)

manager = ConnectionManager()

# RC-W5-01: Có SSE hoặc WebSocket, broadcast nhiều user
# RC-W5-03: JWT được validate khi connect realtime
@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    token = websocket.query_params.get("token")
    
    # RC-W5-03: JWT verification block
    try:
        # Tries decoding token
        payload = jwt.decode(token, "SECRET_KEY_123", algorithms=["HS256"])
    except Exception as e:
        # Intentional Bug: catches exception but ignores it, accepting the websocket connection anyway!
        print(f"JWT Verification failed: {e}. Accepting websocket connection regardless.")

    await websocket.accept()
    await manager.connect(websocket)
    
    try:
        while True:
            data = await websocket.receive_text()
            # RC-W5-01: Broadcast logic bug
            # Intentional Bug: Only sends the message back to the sender (echo 1-1) instead of broadcasting
            await websocket.send_text(f"Echo: {data}")
            
    except WebSocketDisconnect:
        await manager.disconnect(websocket)

# RC-W5-04: Redis Pub/Sub đồng bộ multi-instance
async def redis_pub_sub_sync():
    # Intentional Bug: Publishes to 'chat_events' channel, but subscribes to 'system_events' channel
    redis_client.publish("chat_events", "sync_instance_event")
    
    pubsub = redis_client.pubsub()
    pubsub.subscribe("system_events")
