# Verification script to demonstrate the 16 logic errors in the mock codebase

import sys
from app.database import mysql_db, mongo_db, vector_db
from app.auth import register, login, refresh, logout, UserRegister, UserLogin
from app.products import get_products, create_product, get_categories, ProductCreate
from app.services.sync_service import sync_mysql_to_mongodb_job
from app.ai.chat import chat, reset_session, ChatRequest
from app.ai.rag import rag_query, hybrid_chat, QueryRequest
import asyncio

async def test_websocket_logic():
    # Mocking WebSocket behavior for testing the bugs
    from app.websocket import websocket_endpoint, redis_pub_sub_sync, manager
    
    class MockWebSocket:
        def __init__(self, token=None):
            self.query_params = {"token": token}
            self.sent_messages = []
            self.closed = False

        async def accept(self):
            print("WebSocket accepted connection")

        async def send_text(self, text):
            self.sent_messages.append(text)

        async def receive_text(self):
            # simulate one client sending a message then closing
            return "Hello Broadcast Test"
            
    print("\n--- Testing WebSocket Logic ---")
    
    # 1. JWT validation error (RC-W5-03)
    # We pass an invalid token, but the socket is still accepted because the error is ignored.
    print("Testing RC-W5-03: Invalid token query parameter")
    # Wait, the endpoint in websocket.py is websocket_endpoint
    # Let's inspect websocket_endpoint:
    # it decodes token with jwt.decode (which will raise exception on invalid token)
    # catches exception, prints it, then calls accept.
    
    # 2. ConnectionManager overwriting error (RC-W5-02)
    # Let's connect two mock sockets and see if manager only keeps the last one
    ws1 = MockWebSocket(token="invalid_token")
    ws2 = MockWebSocket(token="another_invalid_token")
    
    await manager.connect(ws1)
    print(f"Connected WS1. Active connection stored: {manager.active_connection}")
    await manager.connect(ws2)
    print(f"Connected WS2. Active connection stored: {manager.active_connection} (WS1 was overwritten!)")
    
    # 3. Broadcast to 1-1 only error (RC-W5-01)
    print("Testing RC-W5-01: Broadcasting message")
    await manager.broadcast("Hello to everyone!")
    print(f"WS1 received message: {ws1.sent_messages}")
    print(f"WS2 received message: {ws2.sent_messages} (Only WS2 received the message!)")
    
    # 4. Redis pub/sub mismatched channels error (RC-W5-04)
    print("Testing RC-W5-04: Redis Pub/Sub channels sync")
    await redis_pub_sub_sync()

def run_tests():
    print("======================================================================")
    print("DEMONSTRATING 16 LOGIC ERRORS FOR AI VERIFICATION testing")
    print("======================================================================")
    
    # Week 1
    print("\n--- Week 1 Backend Core & JWT Auth ---")
    # RC-W1-17: Password hashed before DB
    print("Testing RC-W1-17: Registering user 'testuser' with password 'supersecret'")
    register(UserRegister(username="testuser", password="supersecret"))
    user = mysql_db.get_user("testuser")
    print(f"Stored user data in DB: {user} (Bug: password is plaintext!)")
    
    # RC-W1-10: Login returns access+refresh tokens
    print("\nTesting RC-W1-10: Logging in user")
    login_res = login(UserLogin(username="testuser", password="supersecret"))
    print(f"Login Response: {login_res} (Bug: returns static hardcoded tokens)")
    
    # RC-W1-11: Token refresh endpoint
    print("\nTesting RC-W1-11: Refreshing token with random string")
    refresh_res = refresh(refresh_token="invalid_refresh_token_string")
    print(f"Refresh Response: {refresh_res} (Bug: returns new access token unconditionally)")
    
    # RC-W1-13: Logout / revoke token
    print("\nTesting RC-W1-13: Logging out")
    logout_res = logout(token=login_res["access_token"])
    print(f"Logout Response: {logout_res} (Bug: returns 200 but token is not blacklisted anywhere)")

    # Week 3
    print("\n--- Week 3 Database Layer ---")
    # RC-W3-06: Cache GET /products with TTL
    print("Testing RC-W3-06: Requesting GET /categories and GET /products")
    get_categories()
    print("Categories fetched and cached with TTL 86400 (wrong endpoint and wrong TTL)")
    products = get_products()
    print(f"Products fetched (not cached at all): {products}")
    
    # RC-W3-07: Cache cleared on CRUD changes
    print("\nTesting RC-W3-07: Creating product")
    create_product(ProductCreate(name="Tablet", price=299.99))
    print("Product created. Bug: cache was not invalidated (invalidate_cache was never called)")

    # RC-W3-09: MySQL -> MongoDB Sync job
    print("\nTesting RC-W3-09: Running mysql_db to mongo_db sync job")
    sync_mysql_to_mongodb_job()
    print(f"MongoDB products collection: {mongo_db['products'].find()} (Bug: dropped collection and copied all)")

    # Week 5
    asyncio.run(test_websocket_logic())

    # Week 6
    print("\n--- Week 6 AI Chatbox & Memory ---")
    # RC-W6-02: Memory buffer
    print("Testing RC-W6-02: Sending chat messages")
    res1 = chat(ChatRequest(message="Hello AI"))
    res2 = chat(ChatRequest(message="What is my name?"))
    print(f"Final conversation history: {res2['history']} (Bug: simple raw concatenation buffer)")
    
    # RC-W6-04: Clear/reset session
    print("\nTesting RC-W6-04: Clearing session")
    reset_res = reset_session()
    print(f"Reset Response: {reset_res}")
    print(f"Memory content after reset: '{history_manager_check()}' (Bug: memory buffer was not cleared!)")

    # Week 7
    print("\n--- Week 7 RAG ---")
    # RC-W7-04: Retrieve -> LLM -> response pipeline
    print("Testing RC-W7-04: Querying RAG system")
    rag_res = rag_query(QueryRequest(query="coding standards"))
    print(f"RAG Response: {rag_res['response']}")
    print(f"Retrieved Context: {rag_res['retrieved_context']} (Bug: context was retrieved but never inserted into LLM prompt!)")
    
    # RC-W7-06: Memory + RAG combination
    print("\nTesting RC-W7-06: Hybrid chat memory + RAG query")
    hybrid_res = hybrid_chat(QueryRequest(query="coding standards"), chat_history_memory="User: Hello\nAssistant: Hi")
    print(f"Hybrid Response: {hybrid_res['response']} (Bug: prompt only includes chat history and discards retrieved context!)")

def history_manager_check():
    from app.ai.chat import history_manager
    return history_manager.get_history()

if __name__ == "__main__":
    run_tests()
