import xml.etree.ElementTree as ET

import pandas as pd

root = ET.parse("data/raw/L-2.xml").getroot()
body = root.find("Body")

rows = []
part = None
for el in body:
    if el.tag == "Heading":                  # blank 1
        name = " ".join(" ".join(el.find("TitleText").itertext()).split())
        number = el.findtext("Label")
        if el.get("level") == "1":      # a new Part starts
            part = name                 # blank 2
        elif part == "Standard Hours, Wages, Vacations and Holidays" and number and "[Repealed" not in name:
            rows.append({"number": number, "name": name})

divisions = pd.DataFrame(rows)
divisions.to_csv("data/divisions.csv", index=False)     # blank 3
print(len(divisions), "divisions")
print(divisions[divisions["number"].isin(["DIVISION I", "DIVISION X", "DIVISION XI"])])
