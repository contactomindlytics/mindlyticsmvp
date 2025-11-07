import asyncio
import pytest

from src.core.database import AsyncSessionLocal
from src.domain.repositories import user_repository
from src.core.errors import AuthorizationError


def test_company_owned_repo_blocks_without_company_id():
    async def run():
        async with AsyncSessionLocal() as db:
            with pytest.raises(AuthorizationError):
                # Probar que llamar get() sin company_id está prohibido
                await user_repository.get(db, id=1)
    asyncio.run(run())