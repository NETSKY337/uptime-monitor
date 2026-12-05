import asyncio
import aiohttp
from core.models import TargetService, CheckResult
from core.timer import AsyncTimer
from core.decorators import async_retry

class HealthChecker(object):
    def __init__(self, session: aiohttp.ClientSession):
        self._session = session

    async def check(self, target: TargetService):
        timeout = aiohttp.ClientTimeout(total=target.timeout_sec)
        is_up = False
        status_code = None
        error_message = None
        try:
            async with AsyncTimer() as timer:
                status_code = await self._fetch(target.url, timeout)

        except asyncio.TimeoutError:
            error_message = "Request timed out"

        except aiohttp.ClientError:
            error_message = "Connection error"

        else:
            if status_code == target.expected_status:
                is_up = True
            else:
                error_message = "Status code not expected"

        finally:
            print("Check end")

        return CheckResult(service_name=target.name, is_up=is_up, status_code=status_code, latency_ms=timer.elapsed_ms, error_message=error_message, slow_threshold_ms=target.slow_threshold_ms)

    @async_retry(attempts=3, delay=0.5)
    async def _fetch(self, url: str, timeout: aiohttp.ClientTimeout) -> int:
        async with self._session.get(url, timeout=timeout) as response:
            return response.status

