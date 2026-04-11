# src/splitter.py
from typing import List, Dict, Tuple, Literal

def order_and_split(items: List[Dict]) -> Tuple[List[Dict], List[Dict], List[Dict]]:
    sorted_items = sorted(items, key=lambda x: x["autonomy_score"], reverse=True)
    n = len(sorted_items)
    third = (n + 2) // 3

    human      = [{"control_mode": "human", **item} for item in sorted_items[:third]]
    assisted   = [{"control_mode": "assisted", **item} for item in sorted_items[third:2 * third]]
    autonomous = [{"control_mode": "autonomous", **item} for item in sorted_items[2 * third:]]

    return human, assisted, autonomous
