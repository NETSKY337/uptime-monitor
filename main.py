import asyncio
import tomllib
import aiohttp
from core.checker import HealthChecker
from core.models import TargetService, CheckResult
from core.exceptions import InvalidTargetConfigError
import datetime
from core.decorators import async_retry

with open('config/targets.toml', 'rb') as f:
    services = []
    for target in tomllib.load(f)['services']:
        services.append(TargetService(**target))
for service in services:
    print(service)

# некорректный url
try:
    TargetService(name = "Google",
        url = "google.com",
        interval_sec = 10,
        timeout_sec = 3,
        expected_status = 200,
        slow_threshold_ms = 400)
except InvalidTargetConfigError as e:
    print(e)
# таймаут равный интервалу
try:
    TargetService(name = "Google",
        url = "https://google.com",
        interval_sec = 5,
        timeout_sec = 5,
        expected_status = 200,
        slow_threshold_ms = 400)
except InvalidTargetConfigError as e:
    print(e)
# некорректный http статус
try:
    TargetService(name = "Google",
        url = "https://google.com",
        interval_sec = 10,
        timeout_sec = 3,
        expected_status = 999,
        slow_threshold_ms = 400)
except InvalidTargetConfigError as e:
    print(e)
# наивный datetime.now()
try:
    CheckResult(service_name = "Google",
        is_up = False,
        status_code = 200,
        latency_ms = 50,
        checked_at= datetime.datetime.now(),
        slow_threshold_ms = 500)
except InvalidTargetConfigError as e:
    print(e)

async def main():
    async with aiohttp.ClientSession() as session:
        test = TargetService(name="Google",
                      url="https://google.cogfdm",
                      interval_sec=10,
                      timeout_sec=3,
                      expected_status=200,
                      slow_threshold_ms=400)
        test_object = HealthChecker(session)
        await test_object.check(test)
        calls = 0
        @async_retry()
        async def test():
            nonlocal calls
            if calls < 2:
                calls += 1
                raise asyncio.TimeoutError()
            return 200
        await test()


asyncio.run(main())