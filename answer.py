import json

import pandas as pd

from prompt import SYSTEM

ANSWER_SCHEMA = {
    "type": "object",
    "properties": {
        "covered": {"type": "boolean"},
        "answer": {"type": "string"},
        "cited_sections": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["covered", "answer", "cited_sections"],
    "additionalProperties": False,
}


def label(number):
    """Return 's. 235' for the Code and 'Reg. 30' for the regulations."""
    if number.startswith("Reg."):
        return number
    return "s. " + number


def build_context(numbers, sections):
    """Return the full text of each picked section, ready to give to Claude."""
    if not numbers:
        return "No sections were provided."
    by_number = sections.set_index("section")
    blocks = []
    for number in numbers:
        row = by_number.loc[number]
        blocks.append(f"[{label(number)}] {row['division']}\n{row['text']}")
    return "\n\n".join(blocks)


def list_divisions(divisions):
    """Return one line per division, like 'DIVISION X: Individual Terminations of Employment'."""
    lines = []
    for row in divisions.itertuples():
        lines.append(f"{row.number}: {row.name}")
    return "\n".join(lines)


def clean_citation(text):
    """Turn 's. 230(1)' into '230', so it matches our section numbers."""
    return text.removeprefix("s. ").split("(")[0].strip()


def answer_question(client, question, numbers, sections, divisions):
    """Ask Claude to answer using only the picked sections."""
    context = build_context(numbers, sections)
    response = client.beta.messages.create(
        model="claude-opus-5-5",
        max_tokens=8192,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        output_config={"effort": "medium",
                       "format": {"type": "json_schema", "schema": ANSWER_SCHEMA}},
        system=SYSTEM,
        messages=[{"role": "user",
                   "content": f"Divisions of Part III:\n{list_divisions(divisions)}"
                              f"\n\nSections:\n\n{context}\n\nQuestion: {question}"}],
    )
    if response.stop_reason == "refusal":
        return {"covered": False, "answer": "This question couldn't be answered.", "cited_sections": []}
    text = next(block.text for block in response.content if block.type == "text")
    result = json.loads(text)
    cited = [clean_citation(number) for number in result["cited_sections"]]
    result["cited_sections"] = list(dict.fromkeys(cited))      # drop repeats, keep the order
    return result


if __name__ == "__main__":
    code = pd.read_csv("data/sections.csv", dtype={"section": str})
    regs = pd.read_csv("data/regulations.csv", dtype={"section": str})
    sections = pd.concat([code, regs], ignore_index=True)

    context = build_context(["229.1", "Reg. 11.1"], sections)
    print(context)
    assert label("235") == "s. 235"
    assert label("Reg. 30") == "Reg. 30"
    assert context.startswith("[s. 229.1] Individual Terminations of Employment\n")
    assert "\n\n[Reg. 11.1] Canada Labour Standards Regulations\n" in context
    assert build_context([], sections) == "No sections were provided."
    print("Context checks passed")

    divisions = pd.read_csv("data/divisions.csv", dtype=str)
    assert "DIVISION X: Individual Terminations of Employment" in list_divisions(divisions).split("\n")
    assert clean_citation("s. 230(1)") == "230"
    assert clean_citation("Reg. 30") == "Reg. 30"
    assert clean_citation("206.1") == "206.1"
    print("Division and citation checks passed")
