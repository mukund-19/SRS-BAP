import asyncio
import time
from collections import deque
from typing import Deque
import logging

logger = logging.getLogger(__name__)


class RateLimiter:
    def __init__(self, max_requests: int = 15, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.request_times: Deque[float] = deque()
        self._lock = asyncio.Lock()

    async def acquire(self) -> None:
        async with self._lock:
            current_time = time.time()

            while self.request_times and self.request_times[0] <= current_time - self.window_seconds:
                self.request_times.popleft()

            if len(self.request_times) >= self.max_requests:
                oldest_request = self.request_times[0]
                wait_time = self.window_seconds - (current_time - oldest_request)

                if wait_time > 0:
                    logger.warning(f"Rate limit reached. Waiting {wait_time:.2f} seconds...")
                    await asyncio.sleep(wait_time)

                    current_time = time.time()
                    while self.request_times and self.request_times[0] <= current_time - self.window_seconds:
                        self.request_times.popleft()

            self.request_times.append(time.time())
            logger.info(f"Request acquired. {len(self.request_times)}/{self.max_requests} in current window")

    def get_current_count(self) -> int:
        current_time = time.time()
        while self.request_times and self.request_times[0] <= current_time - self.window_seconds:
            self.request_times.popleft()
        return len(self.request_times)
