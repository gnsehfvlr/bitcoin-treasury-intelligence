import asyncio
import json
import logging
import os

from .collectors import sec_companyfacts, verify_mara_filing
from .db import Base, SessionLocal, engine
from .main import refresh_btc_price
from .seed import seed

logging.basicConfig(level=logging.INFO)


async def run():
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed(db)
        try:
            result = await verify_mara_filing(db)
            print(json.dumps({"mara_filing": result}))
        except Exception as error:
            print(json.dumps({"mara_filing_error": str(error)}))
    await refresh_btc_price()
    user_agent = os.getenv("SEC_USER_AGENT", "")
    if user_agent:
        try:
            data = await sec_companyfacts("0001050446", user_agent)
            print(
                json.dumps(
                    {
                        "sec_companyfacts": {
                            "cik": data["cik"],
                            "name": data.get("entityName"),
                            "taxonomies": list(data["facts"]),
                        }
                    }
                )
            )
        except Exception as error:
            print(json.dumps({"sec_companyfacts_error": str(error)}))


if __name__ == "__main__":
    asyncio.run(run())
