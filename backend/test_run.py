import os
os.environ["LANGCHAIN_TRACING_V2"] = "false"
os.environ["LANGSMITH_TRACING"] = "false"

import asyncio
from app.agents.orchestrator import skinmatch_orchestrator

async def main():
    print("Invoking orchestrator...")
    res = await skinmatch_orchestrator.ainvoke({
        "request_id": "1",
        "user_id": "11111111-2222-3333-4444-555555555555",
        "request_type": "routine_generation",
        "user_profile": {"skin_type": "oily"}
    })
    print("Result keys:", list(res.keys()))
    print("Routine steps count:", len(res.get("generated_routine", {}).get("morning_steps", [])))

asyncio.run(main())

