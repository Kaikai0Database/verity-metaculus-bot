"""Live preflight verification for Verity Metaculus Forecasting Bot (prints NO secrets)."""

from __future__ import annotations

import asyncio
import os
import pathlib

import dotenv

ROOT = pathlib.Path(__file__).resolve().parent
dotenv.load_dotenv(ROOT / ".env")
dotenv.load_dotenv(ROOT / ".env.local")

from bot_helpers import _is_real_env
from forecasting_tools import MetaculusClient
from integrations.keenable_searcher import KeenableSearcher
from main import resolve_verity_llms


async def verify() -> None:
    has_metac = _is_real_env("METACULUS_TOKEN")
    llm_keys = [k for k in ("OPENROUTER_API_KEY", "GEMINI_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY") if _is_real_env(k)]
    print(f"[1/4] Env check -> METACULUS_TOKEN present: {has_metac} | Active LLM keys: {llm_keys or 'MISSING (need 1 LLM key)'}")
    assert has_metac, "METACULUS_TOKEN missing!"

    client = MetaculusClient()
    print(f"[2/4] SDK Tournament IDs -> Seasonal={client.CURRENT_AI_COMPETITION_ID}, MiniBench={client.CURRENT_MINIBENCH_ID}")
    test_qs = client.get_all_open_questions_from_tournament("bot-testing-area")
    print(f"[3/4] Live Metaculus API fetch -> bot-testing-area open questions: {len(test_qs)} (first: {test_qs[0].question_text[:70]}...)" if test_qs else "[3/4] bot-testing-area open questions: 0")

    res = await KeenableSearcher().invoke("Metaculus AI forecasting benchmark")
    print(f"[4/4] Live Keenable Keyless Web Search -> retrieved {len(res):,} chars of search context with $0 key!")
    assert len(res) > 100, "Keenable keyless search returned insufficient text"

    cfg = resolve_verity_llms()
    print(f"[Summary] Bot pipeline wired cleanly (researcher={cfg['researcher']}).")


if __name__ == "__main__":
    asyncio.run(verify())
