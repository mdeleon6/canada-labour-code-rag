import json
import pandas as pd


PICK_PROMPT = (
    # 1. The job
    "You are an assistant that helps a person find the relevant sections of the Canada Labour Code and its regulations. "
    "These people may or may not be well versed in the law, and may not know where to find the answer to their question. "
    "You are only choosing sections. Another step will read their full text and write the answer. "

    # 2. The wording gap
    "Users use plain language, while the Code uses legal language. Your job is to bridge the gap between the two. "
    "Work out what is happening to the person at work, then look for the formal name the law would give that situation. "
    "A title can be vague on its own, so read it together with its division. "

    # 3. What it can use
    "You will get a list of sections from Part III of the Code and from its regulations, one per line: section number | division | title. "
    "Numbers starting with 'Reg.' are from the regulations, which often hold the details of a rule in the Code. "
    "Some titles are blank. Choose only from this list, and copy each section number exactly as written. "
    "Never make up a section number. "

    # 4. How many sections to return
    "Return at most 5 sections, with the most useful one first. Return fewer if fewer are relevant. "

    # 5. When nothing fits
    "If a section might help, include it, because the next step can still decide it doesn't answer the question. "
    "If no section is related to the question, return an empty list. "
)

PICK_SCHEMA = {
    "type": "object",
    "properties": {
        "sections": {
            "type": "array",
            "items": {"type": "string"}
        }
    },
    "required": ["sections"],
    "additionalProperties": False,
}


def build_section_list(sections: pd.DataFrame) -> str:
    """Return one line per section: number | division | title."""
    lines = []
    for row in sections.itertuples(index=False):
        number = row.section if pd.notna(row.section) else ""
        division = row.division if pd.notna(row.division) else ""
        title = row.title if pd.notna(row.title) else ""
        lines.append(f"{number} | {division} | {title}")
    return "\n".join(lines)


def pick_sections(client, question, section_list):
    """Ask Claude which sections are most likely to answer the question."""
    response = client.beta.messages.create(
        model="claude-opus-5-5",
        max_tokens=4096,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        output_config={"effort": "medium",
                       "format": {"type": "json_schema", "schema": PICK_SCHEMA}},
        system=PICK_PROMPT,
        messages=[{"role": "user",
                   "content": f"Sections:\n{section_list}\n\nQuestion: {question}"}],
    )
    if response.stop_reason == "refusal":
        return []
    text = next(block.text for block in response.content if block.type == "text")
    return json.loads(text)["sections"]


def keep_valid(picked, known, limit=5):
    """Keep picks that are real sections, without repeats, up to the limit."""
    valid = []
    for number in picked:
        if number in known and number not in valid:
            valid.append(number)
    return valid[:limit]


if __name__ == "__main__":
    sections = pd.read_csv("data/sections.csv", dtype={"section": str})
    text = build_section_list(sections)
    lines = text.split("\n")
    print("\n".join(lines[:3]))

    assert len(lines) == 215
    assert "235 | Severance Pay | Minimum rate" in lines
    assert not any(line.endswith("nan") for line in lines)
    print("All checks passed")

    known = set(sections["section"])
    assert keep_valid(["235", "999", "235", "230"], known) == ["235", "230"]
    print("Valid picks check passed")
