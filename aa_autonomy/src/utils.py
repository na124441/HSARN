# src/utils.py
from typing import List, Dict

def filter_by_disaster(items: List[Dict], disaster: str) -> List[Dict]:
    return [item for item in items if item.get("disaster") == disaster]

def pretty_print_tiers(title: str,
                       human: List[Dict],
                       assisted: List[Dict],
                       autonomous: List[Dict]):
    print(f"\n=== {title.upper()} ===")

    for label, items in [("Human-Control", human),
                         ("Human-Assistance", assisted),
                         ("Full-Autonomy", autonomous)]:
        print(f"\n-- {label} ({len(items)} items) --")
        if not items:
            print("<empty>")
            continue
        print(f"{'Idx':>3} | {'Name/Role':<30} | {'Importance':>2} | {'Score':>6}")
        for idx, item in enumerate(items, start=1):
            name = item.get("name") or item.get("model") or item.get("role")
            imp = item.get("importance")
            score = item.get("autonomy_score")
            print(f"{idx:>3} | {str(name)[:30]:<30} | {imp:>12} | {score:>6.3f}")
