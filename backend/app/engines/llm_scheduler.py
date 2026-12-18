"""Bounded single-user CPU inference scheduler for Ollama requests.

Prevents concurrent local LLM generations from thrashing CPU/RAM on
laptop hardware (e.g., AMD Ryzen 5 5500U, 16 GB RAM, CPU-only inference),
and ensures cancelled/expired Shield requests are never queued or retained.
"""

import asyncio
from contextlib import asynccontextmanager

# Single active Ollama generation at a time on CPU-only hardware
LLM_INFERENCE_SEMAPHORE = asyncio.Semaphore(1)

# Recommended thread count for 6-core / 12-thread CPU inference
DEFAULT_CPU_THREADS = 6


@asynccontextmanager
async def acquire_llm_slot(acquire_timeout: float = 2.0):
    """Acquire the bounded LLM slot with a short timeout so Shield never queues indefinitely."""
    await asyncio.wait_for(LLM_INFERENCE_SEMAPHORE.acquire(), timeout=acquire_timeout)
    try:
        yield
    finally:
        LLM_INFERENCE_SEMAPHORE.release()
