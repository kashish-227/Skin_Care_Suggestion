import asyncio
from app.agents.routine.agent import RoutineAgent

async def run():
    print("Starting RoutineAgent...")
    res = await RoutineAgent.generate({"user_profile": {"skin_type": "oily"}})
    print("Routine completed successfully! Steps:", len(res["generated_routine"]["morning_steps"]))

asyncio.run(run())

