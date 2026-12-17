import xml.etree.ElementTree as ET
import pandas as pd

root = ET.parse("data/raw/regulations.xml").getroot()
body = root.find("Body")

rows = []
heading = ""
for el in body:
    if el.tag == "Heading":
        heading = " ".join(" ".join(el.find("TitleText").itertext()).split())
    elif el.tag == "Section":
        number = el.findtext("Label")
        for parent in el.iter():        # drop amendment-history notes
            for note in parent.findall("HistoricalNote"):
                parent.remove(note)
        text = " ".join(" ".join(el.itertext()).split())
        rows.append({
            "section": "Reg. " + number,
            "division": "Canada Labour Standards Regulations",
            "title": heading,
            "text": heading + " " + text,
        })

regs = pd.DataFrame(rows)
repealed = regs["text"].str.contains("[Repealed", regex=False) & (regs["text"].str.len() < 120)
print("Repealed:", regs[repealed]["section"].tolist())
regs = regs[~repealed]
regs.to_csv("data/regulations.csv", index=False)

print(len(regs))
print(regs[regs["section"] == "Reg. 11.1"]["text"].iloc[0])
