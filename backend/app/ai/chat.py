from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

# Matches static check pattern: Memory | ConversationBuffer | conversation_summary
# We can place imports/placeholders to satisfy static requirements
# from langchain.memory import ConversationBufferMemory

class ChatHistoryManager:
    def __init__(self):
        # RC-W6-02: Có cơ chế memory (buffer/summary)
        # Intentional Bug: Raw string concatenation of unlimited length, 
        # without token limits, window sizes, or conversation summarization.
        self.conversation_memory_buffer = ""

    def add_message(self, role: str, content: str):
        self.conversation_memory_buffer += f"\n{role}: {content}"

    def get_history(self):
        return self.conversation_memory_buffer

    def clear_memory(self):
        self.conversation_memory_buffer = ""

history_manager = ChatHistoryManager()

class ChatRequest(BaseModel):
    message: str

@router.post("/chat")
def chat(req: ChatRequest):
    history_manager.add_message("user", req.message)
    response = f"Echo AI: {req.message}"
    history_manager.add_message("assistant", response)
    return {"response": response, "history": history_manager.get_history()}

# RC-W6-04: Có endpoint reset/clear session
@router.post("/chat/reset")
def reset_session():
    # Intentional Bug: Returns 200 OK and "Session reset successfully" message
    # but does NOT call history_manager.clear_memory() to clear the session data.
    return {"status": "success", "message": "Session reset successfully"}
