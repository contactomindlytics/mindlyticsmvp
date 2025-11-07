import asyncio
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import settings
from src.core.database import create_tables, AsyncSessionLocal
from src.core.security import encrypt_text
from src.domain.repositories import integration_account_repository
from src.domain.schemas.integration_account import IntegrationAccountCreate


async def main():
    # ensure tables
    await create_tables()
    async with AsyncSessionLocal() as db:  # type: AsyncSession
        # use last company/user ids
        # WARNING: this assumes dev DB contains at least one company/user; for quick check we reuse IDs 1 if present
        # Better: query max ids from users; but keep simple for repro
        from sqlalchemy import text
        res = await db.execute(text("SELECT id, company_id FROM users ORDER BY id DESC LIMIT 1"))
        row = res.first()
        if not row:
            print("No users found; run gen_dev_token.py first.")
            return
        user_id = int(row.id)
        company_id = int(row.company_id)

        enc = encrypt_text("3322a891-9131-43c3-96f1-24ee181419fe")
        obj = IntegrationAccountCreate(
            company_id=company_id,
            user_id=user_id,
            provider="hubspot",
            encrypted_tokens=enc,
            scopes=["private_app_token"],
        )
        ia = await integration_account_repository.create(db, obj_in=obj)
        print(f"Created IntegrationAccount id={ia.id} provider={ia.provider} user_id={ia.user_id}")


if __name__ == "__main__":
    asyncio.run(main())