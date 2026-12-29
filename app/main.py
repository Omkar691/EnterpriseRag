# ============================================================
# CRITICAL ORDER:
# 1. Load .env
# 2. Configure logfire
# 3. Import app modules
# ============================================================
from dotenv import load_dotenv

load_dotenv()

import os
import logfire

logfire.configure(token=os.getenv("LOGFIRE_TOKEN"))

# Safe to import app modules now
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, Response
from pydantic import BaseModel

from app.guardrails.rails import initialize_rails, guard
from app.agents.graph import rag_agent


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize NeMo Guardrails at application startup."""
    initialize_rails()
    logfire.info("Guardrails initialized")
    yield


app = FastAPI(title="Enterprise Agentic RAG API", lifespan=lifespan)


class QueryRequest(BaseModel):
    q: str
    thread_id: Optional[str] = "default_user"


@app.get("/")
def home():
    return {"message": "Enterprise LangGraph RAG API is live."}


@app.get("/graph")
def get_graph_image():
    """Returns the Mermaid image of the agent's workflow."""
    try:
        png_bytes = rag_agent.get_graph().draw_mermaid_png()
        return Response(content=png_bytes, media_type="image/png")
    except Exception as e:
        logfire.error(f"Graph image generation failed: {e}")
        return {"error": f"Could not generate graph image: {e}"}


@app.post("/query")
def query(request: QueryRequest):
    """Executes the LangGraph RAG flow with memory."""
    q = request.q
    thread_id = request.thread_id

    initial_state = {
        "messages": [{"role": "user", "content": q}],
        "current_query": q,
        "documents": [],
        "plan": ["Start"],
        "status": "Initializing Graph...",
    }

    config = {"configurable": {"thread_id": thread_id}}

    try:
        # Gate 1: NeMo Guardrails
        rail_fired, rail_response = guard(q)
        logfire.info(
            f"Guard result | fired={rail_fired} | "
            f"response={rail_response!r} | thread={thread_id}"
        )

        if rail_fired:
            return {
                "question": q,
                "answer": rail_response,
                "thought_process": ["Intent: Guardrails Fired", "Retrieval: Skipped"],
                "status": "Blocked by guardrails.",
                "sources": [],
            }

        # Gate 2: LangGraph RAG pipeline
        final_output = rag_agent.invoke(initial_state, config=config)

        return {
            "question": q,
            "answer": final_output.get("final_answer"),
            "thought_process": final_output.get("plan"),
            "status": final_output.get("status"),
            "sources": final_output.get("documents", []),
        }

    except Exception as e:
        logfire.exception(f"Backend execution failed: {e}")
        return {
            "question": q,
            "answer": "I apologize, but I encountered an internal error while processing your request. Please try again later.",
            "thought_process": ["Error encountered during execution."],
            "status": "error",
            "sources": [],
        }