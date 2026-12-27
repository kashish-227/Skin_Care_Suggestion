from typing import List, Dict, Any, Tuple


# Known contraindications and cautionary combinations
INCOMPATIBLE_COMBINATIONS = [
    {
        "ingredients": ["salicylic acid", "retinol"],
        "reason": "Simultaneous application of BHA and retinoids can significantly compromise the lipid barrier and cause excessive peeling or irritation."
    },
    {
        "ingredients": ["glycolic acid", "retinol"],
        "reason": "AHA and retinoids layered concurrently increase irritation risks. Alternate on different evenings."
    },
    {
        "ingredients": ["vitamin c", "retinol"],
        "reason": "Vitamin C (ascorbic acid) operates at a low pH and can destabilize retinol; use Vitamin C in AM and retinol in PM."
    }
]


def check_user_sensitivities(
    product_ingredients: List[str], user_sensitivities: List[str]
) -> List[str]:
    """Deterministic check comparing product ingredients against user allergies / known reactions."""
    flagged = []
    for user_sens in user_sensitivities:
        sens_norm = user_sens.lower().strip()
        if not sens_norm:
            continue
        for ing in product_ingredients:
            if sens_norm in ing.lower():
                flagged.append(f"Contains '{ing}', which matches your reported sensitivity to '{user_sens}'.")
    return flagged


def check_ingredient_interactions(active_ingredients: List[str]) -> List[str]:
    """Deterministic safety rule checking active combinations."""
    warnings = []
    norm_actives = [a.lower() for a in active_ingredients]
    for rule in INCOMPATIBLE_COMBINATIONS:
        req = rule["ingredients"]
        if all(any(r in a for a in norm_actives) for r in req):
            warnings.append(rule["reason"])
    return warnings

