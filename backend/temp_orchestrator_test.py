import asyncio, io, sys, os
sys.path.append(r'D:/ksproject/backend')
from PIL import Image
from app.agents.orchestrator import skinmatch_orchestrator

async def run():
    img = Image.new('RGB', (300,300), color=(200,160,140))
    buf = io.BytesIO()
    img.save(buf, format='JPEG')
    initial_state = {
        'request_id': 'req-test-2',
        'user_id': '11111111-2222-3333-4444-555555555555',
        'request_type': 'product_research',
        'research_query': {'category': 'cleanser'},
        'user_profile': {'skin_type':'dry','sensitivities':['fragrance']},
        'errors': [],
        'completed_steps': []
    }
    result = await skinmatch_orchestrator.ainvoke(initial_state)
    print('Result keys:', list(result.keys()))
    print('discovered count:', len(result.get('discovered_products', [])))
    print('ingredient_research count:', len(result.get('ingredient_research', [])))
    print('safety_results count:', len(result.get('safety_results', [])))
    print('comparison_results count:', len(result.get('comparison_results', [])))
    print('completed steps:', result.get('completed_steps'))

asyncio.run(run())
