import asyncio
import time

async def handle(number):
    await asyncio.sleep(2)
    return number

if __name__ == "__main__":
    start = time.perf_counter()
    for i in range(5):
        time.sleep(2)
    print("Последовательно, с:", round(time.perf_counter()-start, 2))
    async def parallel():
        return await asyncio.gather(*(handle(i) for i in range(5)))
    start = time.perf_counter()
    print("Обработаны:", asyncio.run(parallel()), "Параллельно, с:", round(time.perf_counter()-start, 2))
