import asyncio
from sqlalchemy import text
from src.core.database import engine

async def check_tables():
    async with engine.connect() as conn:
        # Check existence via to_regclass
        res_logs = await conn.execute(text("SELECT to_regclass('public.sync_job_logs');"))
        res_log = await conn.execute(text("SELECT to_regclass('public.sync_job_log');"))
        exists_logs = res_logs.scalar()
        exists_log = res_log.scalar()
        print("to_regclass('sync_job_logs'):", exists_logs)
        print("to_regclass('sync_job_log'):", exists_log)

        # Try counts guarded by existence
        if exists_logs:
            cnt_logs = await conn.execute(text("SELECT COUNT(*) FROM public.sync_job_logs;"))
            print("COUNT sync_job_logs:", cnt_logs.scalar())
        else:
            print("COUNT sync_job_logs: (skipped, table not found)")

        if exists_log:
            cnt_log = await conn.execute(text("SELECT COUNT(*) FROM public.sync_job_log;"))
            print("COUNT sync_job_log:", cnt_log.scalar())
        else:
            print("COUNT sync_job_log: (skipped, table not found)")

asyncio.run(check_tables())