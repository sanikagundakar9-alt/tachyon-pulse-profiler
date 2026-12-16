import asyncio
import time
import traceback
from typing import Callable, List, Dict, Any


class EventLoopBlockerDetector:
    """
    Detects synchronous calls blocking the asyncio event loop
    beyond a configurable threshold (default: 20ms).
    """

    def __init__(self, threshold_ms: float = 20.0):
        self.threshold_sec = threshold_ms / 1000.0
        self.blockers: List[Dict[str, Any]] = []

    def wrap_handler(self, func: Callable) -> Callable:
        """Wraps an async coroutine to measure continuous execution blocking time."""
        async def wrapper(*args, **kwargs):
            start = time.perf_counter()
            try:
                return await func(*args, **kwargs)
            finally:
                elapsed = time.perf_counter() - start
                if elapsed > self.threshold_sec:
                    self.blockers.append({
                        "function": func.__name__,
                        "blocked_ms": round(elapsed * 1000, 2),
                        "threshold_ms": round(self.threshold_sec * 1000, 2),
                        "stack_hint": traceback.format_stack(limit=3)
                    })
        return wrapper

    def get_report(self) -> List[Dict[str, Any]]:
        return self.blockers