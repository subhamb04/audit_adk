import pymupdf
import json


UPLOAD_DIR = "./uploaded_files/"
# ---------- Tool 1: PDF Extraction ----------

def extract_text_from_pdf(file: str):
    print("-------Extraction In Progress--------")
    text = ""
    doc = pymupdf.open(UPLOAD_DIR + file)
    for page in doc:
        text += str(page.get_text().encode("utf8"))
    return text


# ---------- Tool 2: Compliance Evaluation ----------

def read_soc():
    print("--------Reading SOC------------")
    with open("./framework/soc2.json", "r") as f:
        framework = json.load(f)
        return {json.dumps(framework, indent=2)}


# ---------- Tool 3: Risk Scoring ----------

import json

def calculate_risk(compliance_json):
    print("-------Calculating Risk Score---------")
    print(compliance_json)

    try:
        if isinstance(compliance_json, str):
            data = json.loads(compliance_json)
        else:
            data = compliance_json
    except Exception as e:
        print("Error parsing input:", e)
        return {"score": 50, "level": "MEDIUM"}

    score = 0

    for item in data.get("controls", []):
        if item["status"] == "NON_COMPLIANT":
            score += 30
        elif item["status"] == "PARTIAL":
            score += 15

    if score >= 60:
        level = "HIGH"
    elif score >= 30:
        level = "MEDIUM"
    else:
        level = "LOW"

    return {"score": score, "level": level}

