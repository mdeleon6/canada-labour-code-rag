from pathlib import Path

import anthropic
import pandas as pd

from picker import build_section_list, keep_valid, pick_sections

PICKS = Path("data/picks_text.csv")


def all_picked(expected, picked):
    """True when every section the answer needs was picked."""
    for number in expected.split(";"):     # blank 1
        if number not in picked:
            return False                     # blank 2
    return True                             # blank 3


assert all_picked("235", ["230", "235"])
assert all_picked("179;Reg. 10", ["Reg. 10", "166", "179"])
assert not all_picked("179;Reg. 10", ["179", "166"])
assert not all_picked("179", [])
print("Scoring checks passed")

code = pd.read_csv("data/sections.csv", dtype={"section": str})
regs = pd.read_csv("data/regulations.csv", dtype={"section": str})
sections = pd.concat([code, regs], ignore_index=True)

old = pd.read_csv("data/questions.csv", dtype=str).assign(source="old")
new = pd.read_csv("data/questions_new.csv", dtype=str).assign(source="new")
questions = pd.concat([old, new], ignore_index=True)
print(len(sections), "sections,", len(questions), "questions")

# Ask Claude once, then reuse the saved picks
if not PICKS.exists():
    client = anthropic.Anthropic()
    section_list = build_section_list(sections)
    known = set(sections["section"])
    rows = []
    for question in questions["question"]:
        picked = pick_sections(client, question, section_list)
        valid = keep_valid(picked, known)
        print(valid, question)
        rows.append({"question": question, "picked": ";".join(valid)})
    pd.DataFrame(rows).to_csv(PICKS, index=False)

# Score the picks
picks = pd.read_csv(PICKS, dtype=str, keep_default_na=False)
results = questions.assign(picked=picks["picked"].str.split(";"))
answerable = results[results["expected_section"] != "none"]

for source, group in answerable.groupby("source"):
    hits = 0
    for row in group.itertuples():
        if all_picked(row.expected_section, row.picked):
            hits += 1
        else:
            print("MISSED:", row.question, "| wanted", row.expected_section, "| got", row.picked)
    print(f"{source} questions, all needed sections picked: {hits} of {len(group)}")
