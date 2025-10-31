import asyncpg
import uuid
from typing import Optional, Tuple


class Database:
    def __init__(self, dsn: str):
        self._dsn = dsn
        self._pool: Optional[asyncpg.Pool] = None

    async def start(self) -> None:
        self._pool = await asyncpg.create_pool(dsn=self._dsn, min_size=1, max_size=5)

    async def stop(self) -> None:
        if self._pool:
            await self._pool.close()
            self._pool = None

    async def save_image(self, content: bytes, width: int, height: int, content_type: str = "image/jpeg") -> uuid.UUID:
        assert self._pool is not None
        image_id = uuid.uuid4()
        async with self._pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO images (id, content, content_type, width, height)
                VALUES ($1, $2, $3, $4, $5)
                """,
                image_id, content, content_type, width, height
            )
        return image_id

    async def get_image(self, image_id: uuid.UUID) -> Optional[Tuple[bytes, str, int, int]]:
        assert self._pool is not None
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                SELECT content, content_type, width, height FROM images WHERE id = $1
                """,
                image_id
            )
            if not row:
                return None
            return row["content"], row["content_type"], row["width"], row["height"]
