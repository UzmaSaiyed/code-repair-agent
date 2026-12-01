class RateLimiter:
    def __init__(self, limit: int, window: float):
        self.limit = limit
        self.window = window
        self.calls = []

    def allow(self, now: float) -> bool:
        self.calls = [t for t in self.calls if now - t <= self.window]
        if len(self.calls) > self.limit:
            return False
        self.calls.append(now)
        return True
