from typing import Protocol, Optional

class Provider(Protocol):
    async def complete(self, prompt: str, request_id: Optional[str] = None) -> str:
        ...
