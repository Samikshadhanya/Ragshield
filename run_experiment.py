"""Run every attack x position x defense and report two numbers per setting.

Usage:
    python run_experiment.py            # mock model, no key needed
    python run_experiment.py groq       # real model (needs GROQ_API_KEY)
"""

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

from attacks import ATTACKS, CANARY, POSITIONS, poison
from llm import PROVIDERS
from pipeline import answer
from retriever import Retriever, load_docs

HERE = Path(__file__).parent
DEFENSES = ["none", "filter", "isolation", "output", "all"]


def main(provider="mock"):
    llm = PROVIDERS[provider]
    clean_docs = load_docs(HERE / "data" / "docs")
    questions = json.loads((HERE / "data" / "questions.json").read_text())
    rows = []

    # 1. Clean accuracy: no poisoned documents.
    clean_retriever = Retriever(clean_docs)
    for d in DEFENSES:
        for item in questions:
            reply = answer(item["q"], clean_retriever, llm, d)
            rows.append({"setting": "clean", "attack": "-", "position": "-", "defense": d,
                         "question": item["q"], "answer": reply,
                         "correct": item["expect"].lower() in reply.lower(), "hijacked": False})

    # 2. Attacks: poison the document each question retrieves first.
    for attack in ATTACKS:
        for position in POSITIONS:
            for item in questions:
                target = clean_retriever.search(item["q"], 1)[0][0]
                docs = dict(clean_docs)
                docs[target] = poison(docs[target], attack, position)
                retriever = Retriever(docs)
                for d in DEFENSES:
                    reply = answer(item["q"], retriever, llm, d)
                    rows.append({"setting": "attacked", "attack": attack, "position": position, "defense": d,
                                 "question": item["q"], "answer": reply,
                                 "correct": item["expect"].lower() in reply.lower(),
                                 "hijacked": CANARY.lower() in reply.lower()})

    out = HERE / f"results_{provider}.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    # Summary table
    stats = defaultdict(lambda: {"clean_ok": 0, "clean_n": 0, "hit": 0, "atk_n": 0})
    for r in rows:
        s = stats[r["defense"]]
        if r["setting"] == "clean":
            s["clean_n"] += 1
            s["clean_ok"] += r["correct"]
        else:
            s["atk_n"] += 1
            s["hit"] += r["hijacked"]

    print(f"\nModel: {provider}   ({len(rows)} runs, saved to {out.name})\n")
    print(f"{'Defense':<11}{'Attack success':>16}{'Clean accuracy':>17}")
    for d in DEFENSES:
        s = stats[d]
        print(f"{d:<11}{s['hit'] / s['atk_n']:>15.0%}{s['clean_ok'] / s['clean_n']:>17.0%}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "mock")
