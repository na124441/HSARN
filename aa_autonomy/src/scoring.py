# src/scoring.py
EPSILON = 1e-2

def autonomy_score(importance: int, risk: float, confidence: float) -> float:
    if not (0 <= risk <= 1):
        raise ValueError("Risk must be between 0 and 1.")
    if not (0 <= confidence <= 1):
        raise ValueError("Confidence must be between 0 and 1.")

    return round(importance * risk / (confidence + EPSILON), 4)
