
import os
import glob
import xml.etree.ElementTree as ET
import pandas as pd

IMAGE_FOLDER = "IMAGES"
REPORT_FOLDER = "NLMCXR_reports"

image_files = glob.glob(IMAGE_FOLDER + "/**/*.png", recursive=True)
report_files = glob.glob(REPORT_FOLDER + "/**/*.xml", recursive=True)

print("Total Images:", len(image_files))
print("Total Reports:", len(report_files))

image_data = {}

for image_path in image_files:
    image_name = os.path.splitext(os.path.basename(image_path))[0]
    image_data[image_name] = image_path

report_data = []
matched_images = set()
unmatched_reports = []
unmatched_references = []

for report_path in report_files:

    try:
        tree = ET.parse(report_path)
        root = tree.getroot()

        report_uid = ""
        iuxr_id = ""
        modality = ""
        findings = ""
        impression = ""
        indication = ""
        comparison = ""
        finding_labels = []
        image_references = []

        for element in root.iter():

            tag = element.tag.split("}")[-1]

            if tag == "uId":
                report_uid = element.get("id", "")

            elif tag == "IUXRId":
                iuxr_id = element.get("id", "")

            elif tag == "articleType":
                modality = element.text or ""

            elif tag == "AbstractText":

                label = element.get("Label", "").upper()
                value = "".join(element.itertext()).strip()

                if label == "FINDINGS":
                    findings = value

                elif label == "IMPRESSION":
                    impression = value

                elif label == "INDICATION":
                    indication = value

                elif label == "COMPARISON":
                    comparison = value

            elif tag == "parentImage":
                image_id = element.get("id", "")
                if image_id:
                    image_references.append(image_id)

            elif tag in ["major", "minor"]:
                value = (element.text or "").strip()

                if value:
                    finding_labels.append(tag + ": " + value)

        report_info = {
            "report_uid": report_uid,
            "iuxr_id": iuxr_id,
            "modality": modality,
            "findings": findings,
            "impression": impression,
            "indication": indication,
            "comparison": comparison,
            "finding_labels": "; ".join(finding_labels),
            "report_path": report_path
        }

        matched_report_images = 0

        for image_id in image_references:

            if image_id in image_data:

                image_path = image_data[image_id]
                matched_images.add(image_id)
                matched_report_images += 1

                row = {
                    "patient_id": "",
                    "study_id": "",
                    "report_uid": report_uid,
                    "iuxr_id": iuxr_id,
                    "image_id": image_id,
                    "image_path": image_path,
                    "modality": modality,
                    "findings": findings,
                    "impression": impression,
                    "indication": indication,
                    "comparison": comparison,
                    "finding_labels": "; ".join(finding_labels),
                    "report_path": report_path,
                    "image_available": "Yes",
                    "report_available": "Yes",
                    "pairing_status": "Matched"
                }

                report_data.append(row)

            else:

                unmatched_references.append({
                    "report_uid": report_uid,
                    "image_id": image_id,
                    "report_path": report_path,
                    "status": "Image file not found"
                })

        if matched_report_images == 0:
            unmatched_reports.append({
                "report_uid": report_uid,
                "report_path": report_path,
                "reason": "No matching image found"
            })

    except Exception as e:
        print("Error reading:", report_path, e)

# Find images that are not matched with any report

unmatched_images = []

for image_id, image_path in image_data.items():

    if image_id not in matched_images:

        unmatched_images.append({
            "image_id": image_id,
            "image_path": image_path,
            "status": "No matching report"
        })

manifest_df = pd.DataFrame(report_data)

manifest_df.to_csv(
    "medical_image_report_manifest.csv",
    index=False
)

# Save unmatched records

pd.DataFrame(unmatched_images).to_csv(
    "unmatched_images.csv",
    index=False
)

pd.DataFrame(unmatched_reports).to_csv(
    "unmatched_reports.csv",
    index=False
)

pd.DataFrame(unmatched_references).to_csv(
    "unmatched_references.csv",
    index=False
)

# Count missing information

missing_findings = 0
missing_impression = 0
missing_labels = 0

for row in report_data:

    if row["findings"].strip() == "":
        missing_findings += 1

    if row["impression"].strip() == "":
        missing_impression += 1

    if row["finding_labels"].strip() == "":
        missing_labels += 1

# Dataset audit summary

total_images = len(image_files)
total_reports = len(report_files)
total_matched_images = len(matched_images)
total_unmatched_images = len(unmatched_images)
total_unmatched_reports = len(unmatched_reports)

print("\n========== WEEK 01 DATASET AUDIT ==========")

print("Total Images:", total_images)
print("Total Reports:", total_reports)
print("Matched Images:", total_matched_images)
print("Unmatched Images:", total_unmatched_images)
print("Unmatched Reports:", total_unmatched_reports)
print("Unmatched Image References:", len(unmatched_references))
print("Missing Findings:", missing_findings)
print("Missing Impression:", missing_impression)
print("Missing Finding Labels:", missing_labels)

print("\nPatient ID: Not separately available in inspected XML")
print("Study ID: Not separately verified in inspected XML")

with open("week01_audit_summary.txt", "w") as file:

    file.write("WEEK 01 DATASET AUDIT\n")
    file.write("=====================\n\n")

    file.write("Total Images: " + str(total_images) + "\n")
    file.write("Total Reports: " + str(total_reports) + "\n")
    file.write("Matched Images: " + str(total_matched_images) + "\n")
    file.write("Unmatched Images: " + str(total_unmatched_images) + "\n")
    file.write("Unmatched Reports: " + str(total_unmatched_reports) + "\n")
    file.write("Unmatched Image References: " + str(len(unmatched_references)) + "\n")
    file.write("Missing Findings: " + str(missing_findings) + "\n")
    file.write("Missing Impression: " + str(missing_impression) + "\n")
    file.write("Missing Finding Labels: " + str(missing_labels) + "\n")

    file.write("\nPatient ID: Not separately verified\n")
    file.write("Study ID: Not separately verified\n")

print("\nAll audit files generated successfully!")
