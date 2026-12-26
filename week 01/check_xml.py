
import xml.etree.ElementTree as ET

tree = ET.parse("NLMCXR_reports/1.xml")
root = tree.getroot()

print("IMAGE REFERENCES")

for element in root.iter("parentImage"):
    print(element.get("id"))

print("\nMESH FINDING LABELS")

for element in root.iter("MeSH"):
    for child in element.iter():
        tag = child.tag.split("}")[-1]
        text = (child.text or "").strip()

        if text:
            print(tag, ":", text)
