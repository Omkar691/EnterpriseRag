import os
import os
os.environ["DEEPEVAL_TELEMETRY_OPT_OUT"] = "YES"
import asyncio
import warnings
warnings.filterwarnings("ignore")

import ragas
import pandas as pd
from dotenv import load_dotenv
from openai import AsyncOpenAI

from ragas.llms import llm_factory
from ragas.embeddings import HuggingFaceEmbeddings
from ragas import SingleTurnSample
from ragas.metrics.collections import (
    Faithfulness,
    AnswerRelevancy,
    ContextPrecision,
    ContextRecall,
    AnswerCorrectness,
)

from deepeval.test_case import LLMTestCase, ToolCall
from deepeval.metrics import ToolCorrectnessMetric

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
JUDGE_GROQ_API_KEY = os.getenv("JUDGE_GROQ_API_KEY")
ACTIVE_JUDGE_KEY = JUDGE_GROQ_API_KEY or GROQ_API_KEY

groq_client = AsyncOpenAI(
    api_key=ACTIVE_JUDGE_KEY,
    base_url="https://groq.com",
)

judge_llm = llm_factory(
    "llama-3.3-70b-versatile",  # Or "openai/gpt-oss-120b" if enabled in your Groq console
    provider="openai",
    client=groq_client,
    temperature=0,
)

ragas_embeddings = HuggingFaceEmbeddings(
    model="Qwen/Qwen3-Embedding-0.6B",
    use_api=False,
)

print(f"Judge LLM  : {type(judge_llm).__name__}")
print(f"Embeddings : {type(ragas_embeddings).__name__} (local -- no API key needed)")
using = "JUDGE_GROQ_API_KEY" if JUDGE_GROQ_API_KEY else "GROQ_API_KEY (fallback)"
print(f"Using Key  : {using}")


async def async_cooldown(seconds =60):
    """Async cooldown - works inside running event loop"""

    print (f" Cooldown {seconds}S (Groq rate limit buffer)... ", end=" ")
    for _ in range(seconds // 10):
        await asyncio.sleep(10)
        print("." ,end="",flush=True)
    print(" Ready.\n")



def show_scores(df, col, title):
    """Colour-coded score table for one metric column."""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")
    for i, row in df.iterrows():
        score = row.get(col, float("nan"))
        if score != score:
            bar = "⬜"
        elif score >= 0.75:
            bar = "🟢"
        elif score >= 0.5:
            bar = "🟡"
        else:
            bar = "🔴"
        q = str(row.get("user_input", f"Sample {i+1}"))[:55]
        print(f"  {bar}  {score:.2f}  |  {q}")
    avg = df[col].mean()
    label = "✅ Good" if avg >= 0.75 else ("⚠️  Fair" if avg >= 0.5 else "❌ Poor")
    print(f"{'─'*60}")
    print(f"  AVG: {avg:.2f}  {label}")
    print(f"{'='*60}\n")
