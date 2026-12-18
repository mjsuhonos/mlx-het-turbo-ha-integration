from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from aiohttp import ClientError, ClientSession
from yarl import URL


class MlxHetTurboApiError(Exception):
    """Raised when mlx-het-turbo cannot be queried."""


@dataclass
class MlxHetTurboClient:
    session: ClientSession
    url: str

    def __post_init__(self) -> None:
        self._base = URL(self.url.rstrip("/"))

    async def hardware(self) -> dict[str, Any]:
        try:
            async with self.session.get(self._base / "api" / "hardware") as resp:
                if resp.status != 200:
                    raise MlxHetTurboApiError(f"hardware failed: HTTP {resp.status}")
                return await resp.json()
        except ClientError as err:
            raise MlxHetTurboApiError(f"connection failed: {err}") from err

    async def validate(self) -> None:
        await self.hardware()
