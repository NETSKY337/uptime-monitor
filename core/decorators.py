import asyncio
import functools
import random
import aiohttp

def async_retry(
    attempts: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    jitter: bool = True,
    retry_on: tuple[type[Exception], ...] = (aiohttp.ClientError, asyncio.TimeoutError),
):
    if not attempts >= 1:
        raise ValueError("attempts must be greater than 0")
    if not delay >= 0:
        raise ValueError("delay must be greater than 0")
    if not backoff >= 1:
        raise ValueError("backoff must be greater than 0")
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            for attemption_index in range(attempts):
                try:
                    return await func(*args, **kwargs)
                except retry_on as error:
                    if attemption_index == attempts - 1:
                        raise
                    sleep_time = delay * (backoff ** attemption_index)
                    # нужен, чтобы при падении сервера не случилась мини ddos атака, из-за того что все 50 сервисов ударили в одну секунду
                    if jitter:
                        sleep_time += random.uniform(0, 0.3)
                    print(f"attempt {attemption_index} failed, {error}, sleeping for {sleep_time}")
                    await asyncio.sleep(sleep_time)
        return wrapper
    return decorator
