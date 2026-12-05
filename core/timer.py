import time
from types import TracebackType

class AsyncTimer:
    def __init__(self):
        self._start = 0.0
        self._end = 0.0


    async def __aenter__(self) -> "AsyncTimer":
        self._start = time.perf_counter()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        self._end = time.perf_counter()
        return False


    @property
    def elapsed_ms(self) -> float:
        return round((self._end - self._start)*1000, 2)