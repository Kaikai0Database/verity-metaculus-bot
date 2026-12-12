"""Offline checks for the free-tier pacing in main.py.

Run with: .venv/Scripts/python.exe tests/test_llm_pacing.py  (no network, no keys).

Why: the Metaculus Cup run on 2026-12-11 fired every question's LLM calls at once,
hit Gemini's free-tier limit (15 requests/min per model) 485 times and failed
17 of 26 questions. Every model request must wait its turn, retries included.
"""

import asyncio
import os
import sys
import time
import types
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import main  # noqa: E402
from forecasting_tools import GeneralLlm  # noqa: E402

CALLS = 5


def resolve_free_gemini_llms() -> dict:
    env = {
        "GEMINI_API_KEY": "offline-test-value",
        "OPENROUTER_API_KEY": "",
        "VERITY_FORECAST_MODEL": "",
        "VERITY_PARSER_MODEL": "",
        "ASKNEWS_CLIENT_ID": "",
        "ASKNEWS_SECRET": "",
        "PERPLEXITY_API_KEY": "",
    }
    with mock.patch.dict(os.environ, env):
        return main.resolve_verity_llms()


async def burst(llms: dict, call_times: list[float]) -> None:
    async def fake_direct_call(self, prompt):
        call_times.append(time.monotonic())
        await asyncio.sleep(0.01)
        return types.SimpleNamespace(data="ok")

    with mock.patch.object(GeneralLlm, "_mockable_direct_call_to_model", fake_direct_call):
        await asyncio.gather(
            *(llms[purpose].invoke("p") for purpose in ["default", "parser"] * CALLS)
        )


def fresh_pacing(requests_per_minute: int):
    """Patch the pacing and drop any limiter built with the production numbers."""
    if hasattr(main, "FreeTierGeneralLlm"):
        main.FreeTierGeneralLlm._limiter = None
    return mock.patch.object(main, "FREE_TIER_PACING", (requests_per_minute, 1), create=True)


def test_free_gemini_requests_are_paced() -> None:
    llms = resolve_free_gemini_llms()
    call_times: list[float] = []
    with fresh_pacing(600):
        asyncio.run(burst(llms, call_times))
    span = call_times[-1] - call_times[0]
    # 10 requests at 600/min with no burst must spread over at least ~0.9 s.
    assert span >= 0.8, f"{len(call_times)} requests fired within {span:.3f}s; not paced"


def test_pacing_survives_main_calling_asyncio_run_twice() -> None:
    llms = resolve_free_gemini_llms()
    with fresh_pacing(6000):
        for _ in range(2):  # main.py runs the seasonal tournament, then minibench
            asyncio.run(burst(llms, []))


def test_paid_models_are_not_paced() -> None:
    with mock.patch.dict(os.environ, {"VERITY_FORECAST_MODEL": "openrouter/google/gemini-2.5-pro"}):
        llms = main.resolve_verity_llms()
    assert not isinstance(llms["default"], getattr(main, "FreeTierGeneralLlm", ())), (
        "paid OpenRouter models should keep their own (much higher) limits"
    )


if __name__ == "__main__":
    failures = 0
    for name, test in list(globals().items()):
        if name.startswith("test_") and callable(test):
            try:
                test()
                print(f"PASS {name}")
            except Exception as error:  # report every test, not just the first failure
                failures += 1
                print(f"FAIL {name}: {type(error).__name__}: {error}")
    sys.exit(1 if failures else 0)
