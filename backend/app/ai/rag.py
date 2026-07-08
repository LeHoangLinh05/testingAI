from fastapi import APIRouter
from pydantic import BaseModel
from ..database import vector_db

router = APIRouter()

def call_llm(prompt: str):
    return f"LLM generated response for prompt: {prompt}"

class QueryRequest(BaseModel):
    query: str

# RC-W7-04: Có pipeline retrieve → LLM → response
@router.post("/rag/query")
def rag_query(req: QueryRequest):
    # Retrieve matching document chunks from vector database
    # Meets pattern: search_coding_standard / RetrievedChunk / RAG / retriev
    retrieved_chunks = vector_db.search_coding_standard(req.query)
    
    # Intentional Bug: Retrieved chunks are NOT included in the prompt sent to the LLM.
    # The LLM is invoked with only the user's query, ignoring context.
    prompt = f"User Question: {req.query}"
    response = call_llm(prompt)
    
    return {
        "response": response,
        "retrieved_context": retrieved_chunks
    }

# RC-W7-06: Kết hợp Memory + RAG
@router.post("/rag/hybrid")
def hybrid_chat(req: QueryRequest, chat_history_memory: str = "User: Hello"):
    # Meets pattern: Memory/conversation and retriev
    retrieved_chunks = vector_db.retrieve(req.query)
    
    # Intentional Bug: Has both retrieval context and conversation history, but
    # only passes the conversation memory to the LLM prompt, ignoring retrieved chunks.
    prompt = f"Conversation History:\n{chat_history_memory}\nUser Query: {req.query}"
    response = call_llm(prompt)
    
    return {
        "response": response
    }
