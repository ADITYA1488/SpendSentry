import asyncio

from sqlalchemy import text
from app.db.session import engine


async def main():
    async with engine.connect() as connection:
        result = await connection.execute(
            text("PRAGMA foreign_keys")
        )

        print("Foreign key enforcement:", result.scalar_one())

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())