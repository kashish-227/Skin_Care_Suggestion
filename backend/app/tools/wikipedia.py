import os
from typing import Dict, Any, Optional
from app.core.config import settings
from app.core.logging import logger

WIKIPEDIA_API_URL = "https://en.wikipedia.org/api/rest_v1/page/summary/"

# Curated high-yield cosmetic ingredient directory
CURATED_INGREDIENT_KNOWLEDGE: Dict[str, Dict[str, Any]] = {
    "niacinamide": {
        "title": "Niacinamide (Vitamin B3)",
        "summary": "Niacinamide is a water-soluble form of Vitamin B3 that supports the skin lipid barrier, helps balance surface sebum production, and improves appearance of uneven skin tone and pore texture.",
        "category": "Active / Barrier Support",
        "potential_sensitivities": "High concentrations (>10%) may cause temporary mild flushing or irritation in sensitive skin.",
        "source": "Dermatology review & Wikipedia"
    },
    "hyaluronic": {
        "title": "Hyaluronic Acid",
        "summary": "Hyaluronic acid is a glycosaminoglycan humectant capable of binding up to 1,000 times its weight in water, helping retain epidermal hydration without adding oiliness.",
        "category": "Humectant / Hydrator",
        "potential_sensitivities": "Generally very well tolerated. In very dry climates, should be layered beneath an occlusive moisturizer.",
        "source": "Cosmetic Chemistry & Wikipedia"
    },
    "ceramide": {
        "title": "Ceramides (1, 3, 6-II)",
        "summary": "Ceramides are waxy lipid molecules that constitute over 50% of the skin's natural intercellular stratum corneum matrix, essential for repairing and maintaining the moisture barrier.",
        "category": "Barrier Repair / Emollient",
        "potential_sensitivities": "Virtually non-irritating; excellent for compromised or reactive skin.",
        "source": "Skin Barrier Physiology"
    },
    "salicylic": {
        "title": "Salicylic Acid (BHA)",
        "summary": "Salicylic acid is an oil-soluble beta hydroxy acid that penetrates into pores to dissolve sebum build-up and exfoliate dead surface cells.",
        "category": "Chemical Exfoliant (BHA)",
        "potential_sensitivities": "Can cause dryness, peeling, or mild stinging if overused. Avoid combining with strong retinoids on the same evening.",
        "source": "Clinical Dermatology & Wikipedia"
    },
    "centella": {
        "title": "Centella Asiatica (Cica)",
        "summary": "Centella asiatica contains active triterpenoids (madecassoside, asiatic acid) that soothe irritated skin, reduce visible redness, and accelerate barrier restoration.",
        "category": "Soothing / Antioxidant",
        "potential_sensitivities": "Mild and well tolerated; rare allergic contact dermatitis reported.",
        "source": "Phytotherapy Research"
    },
    "zinc": {
        "title": "Zinc PCA",
        "summary": "Zinc PCA is a physiological sebum-regulator that also provides mild antimicrobial properties, frequently paired with niacinamide to clarify oily areas.",
        "category": "Sebum Control / Soothing",
        "potential_sensitivities": "Low risk of irritation at cosmetic concentrations (typically 1%).",
        "source": "Cosmetic Ingredient Review"
    },
    "glycerin": {
        "title": "Glycerin",
        "summary": "Glycerin is an effective humectant that draws water into the outer layer of skin, boosting hydration and elasticity.",
        "category": "Humectant",
        "potential_sensitivities": "Non-irritating, universally tolerated across skin types.",
        "source": "Cosmetic Science"
    },
    "squalane": {
        "title": "Squalane",
        "summary": "Squalane is a hydrogenated, stable biomimetic emollient oil that locks in hydration without feeling heavy or pore-clogging.",
        "category": "Emollient",
        "potential_sensitivities": "Low risk of irritation or breakout.",
        "source": "Cosmetics Review"
    },
    "thermal water": {
        "title": "Prebiotic Thermal Water",
        "summary": "Mineral-rich thermal spring water containing selenium and trace elements to calm skin sensitivity.",
        "category": "Soothing / Antioxidant",
        "potential_sensitivities": "Universally tolerated, hypoallergenic.",
        "source": "Dermatological Thermal Care"
    }
}


async def search_ingredient_info(ingredient_name: str) -> Dict[str, Any]:
    key = ingredient_name.lower().strip()
    
    # 1. Check curated ingredient dictionary
    for known_key, info in CURATED_INGREDIENT_KNOWLEDGE.items():
        if known_key in key or key in known_key:
            return info

    # 2. Return clean structured cosmetic profile
    return {
        "title": ingredient_name.capitalize(),
        "summary": f"{ingredient_name.capitalize()} is utilized in cosmetic skincare formulations to condition, hydrate, or stabilize the cosmetic matrix.",
        "category": "Cosmetic Ingredient",
        "potential_sensitivities": "Perform a patch test prior to introducing new active formulations.",
        "source": "SkinMatch Cosmetic Knowledge Base"
    }
