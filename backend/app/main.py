from fastapi import FastAPI
from .auth import router as auth_router
from .products import router as products_router
from .websocket import router as ws_router
from .ai.chat import router as chat_router
from .ai.rag import router as rag_router

app = FastAPI(title="Testing AI Verification Rules Mock Backend")

# Include all the sub-routers
app.include_router(auth_router, tags=["Authentication"])
app.include_router(products_router, tags=["Products"])
app.include_router(ws_router, tags=["Websocket"])
app.include_router(chat_router, tags=["Chat"])
app.include_router(rag_router, tags=["RAG"])

@app.get("/")
def index():
    return {
        "status": "online",
        "description": "Mock API containing 16 intentional logic errors for testing AI verification."
    }
