import asyncio

from app.agent.tools import get_customer, get_order, list_orders
from app.db import engine

async def main() -> None:
    print(await get_customer.ainvoke({"email":"lukas@example.de"}))
    print(await get_order.ainvoke({"order_id": 1}))
    print(await list_orders.ainvoke({"customer_id": 1}))
    await engine.dispose()

asyncio.run(main())

