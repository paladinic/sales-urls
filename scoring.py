def clamp(x, lo, hi):
    return max(lo, min(hi, x))

def compute_final_score(gem: dict) -> int:
    """
    Deterministic score from Gemini attributes.
    Score 0-100.
    """
    fit = gem.get("fit", {}) if isinstance(gem, dict) else {}
    category_fit = int(fit.get("category_fit", 0) or 0)
    buyer_match = int(fit.get("buyer_match", 0) or 0)
    confidence = float(gem.get("confidence", 0.5) or 0.5)

    category_fit = clamp(category_fit, 0, 3)
    buyer_match = clamp(buyer_match, 0, 3)
    confidence = clamp(confidence, 0.0, 1.0)

    # Base points: 0..6 mapped to 0..90
    base = (category_fit + buyer_match) / 6.0 * 90.0

    # Confidence adjusts 70%..100% of base
    mult = 0.7 + 0.3 * confidence
    score = int(round(base * mult))

    return clamp(score, 0, 100)
