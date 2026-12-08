import asyncio
import logging
from .app import flush

async def run():
    while True:
        try:
            await flush()
        except (OSError,ConnectionError,asyncio.TimeoutError) as error:
            logging.warning("Повтор доставки после ошибки: %s",error)
        await asyncio.sleep(1)

if __name__ == "__main__":
    asyncio.run(run())
