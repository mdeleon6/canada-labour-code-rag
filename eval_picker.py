from pathlib import Path

import anthropic
import pandas as pd

from picker import build_section_list, keep_valid, pick_sections

PICKS = Path("data/picks.csv")

sections = pd.read_csv("data/sections.csv", dtype={"section": str})
questions = pd.read_csv("data/questions.csv", dtype=str)

# Ask Claude once, then reuse the saved picks
if not PICKS.exists():
    client = anthropic.Anthropic()
    section_list = build_section_list(sections)
    known = set(sections["section"])
    rows = []
    for question in questions["question"]:
        picked = pick_sections(client, question, section_list)   # blank 1
        valid = keep_valid(picked, known)                     # blank 2
        print(valid, question)
        rows.append({"question": question, "picked": ";".join(valid)})
    pd.DataFrame(rows).to_csv(PICKS, index=False)

# Score the picks
picks = pd.read_csv(PICKS, dtype=str, keep_default_na=False)
results = questions.assign(picked=picks["picked"].str.split(";"))
answerable = results[results["expected_section"] != "none"]

hits = 0
for row in answerable.itertuples():
    if row.expected_section in row.picked:
        hits += 1
    else:
        print("MISSED:", row.question, "| wanted", row.expected_section, "| got", row.picked)
print(f"Right section picked: {hits} of {len(answerable)}")
