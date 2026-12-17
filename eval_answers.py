from pathlib import Path

import anthropic
import pandas as pd

from answer import answer_question

ANSWERS = Path("data/answers_short.csv")

code = pd.read_csv("data/sections.csv", dtype={"section": str})
regs = pd.read_csv("data/regulations.csv", dtype={"section": str})
sections = pd.concat([code, regs], ignore_index=True)

old = pd.read_csv("data/questions.csv", dtype=str)
new = pd.read_csv("data/questions_new.csv", dtype=str)
questions = pd.concat([old, new], ignore_index=True)
divisions = pd.read_csv("data/divisions.csv", dtype=str)
picks = pd.read_csv("data/picks_text.csv", dtype=str, keep_default_na=False)
questions = questions.merge(picks, on="question")
print(len(questions), "questions")

# Start from any answers already saved, and only ask Claude for the rest
rows = []
if ANSWERS.exists():
    rows = pd.read_csv(ANSWERS, dtype=str, keep_default_na=False).to_dict("records")
done = {row["question"] for row in rows}

client = anthropic.Anthropic()
for row in questions.itertuples():
    if row.question in done:
        continue
    numbers = [n for n in row.picked.split(";") if n]
    result = answer_question(client, row.question, numbers, sections, divisions)
    rows.append({
        "question": row.question,
        "expected_section": row.expected_section,
        "picked": row.picked,
        "covered": str(result["covered"]),
        "answer": result["answer"],
        "cited_sections": ";".join(result["cited_sections"]),
    })
    pd.DataFrame(rows).to_csv(ANSWERS, index=False)      # save after every answer
    print(len(rows), row.question)

# Check each answer
right = 0
for row in rows:
    needed = set(row["expected_section"].split(";"))
    cited = set(row["cited_sections"].split(";")) - {""}
    given = set(row["picked"].split(";"))
    problems = []
    if row["expected_section"] == "none":
        if row["covered"] == "True":
            problems.append("should say not covered")
    else:
        if row["covered"] == "False":
            problems.append("should be covered")
        if not needed <= cited:
            problems.append(f"didn't cite {sorted(needed - cited)}")
    if not cited <= given:
        problems.append(f"cited sections it wasn't given {sorted(cited - given)}")
    if problems:
        print("CHECK:", row["question"], "|", "; ".join(problems))
    else:
        right += 1
print(f"Passed the citation checks: {right} of {len(rows)}")
