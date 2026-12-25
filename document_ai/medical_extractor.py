

import re


TEST_NAMES = [
    "BLOOD UREA NITROGEN",
    "TOTAL CHOLESTEROL",
    "NON-HDL CHOLESTEROL",
    "HDL CHOLESTEROL",
    "LDL CHOLESTEROL",
    "VLDL CHOLESTEROL",
    "CHOL / HDL RATIO",
    "TRIGLYCERIDES",
    "THYROID STIMULATING HORMONE (TSH)",
    "ESTIMATED AVERAGE GLUCOSE (eAG)",
    "NEUTROPHIL LYMPHOCYTE RATIO (NLR)",
    "BILIRUBIN CONJUGATED (DIRECT)",
    "BILIRUBIN (INDIRECT)",
    "ALANINE AMINOTRANSFERASE (ALT/SGPT)",
    "ASPARTATE AMINOTRANSFERASE (AST/SGOT)",
    "PHOSPHORUS, INORGANIC",
    "ALKALINE PHOSPHATASE",
    "PLATELET COUNT",
    "GLUCOSE, FASTING",
    "CREATININE",
    "UREA",
    "URIC ACID",
    "CALCIUM",
    "SODIUM",
    "POTASSIUM",
    "CHLORIDE",
    "BILIRUBIN, TOTAL",
    "PROTEIN, TOTAL",
    "ALBUMIN",
    "GLOBULIN",
    "A/G RATIO",
    "HBA1C, GLYCATED HEMOGLOBIN",
    "HBA1C GLYCATED HEMOGLOBIN",
    "HAEMOGLOBIN",
    "HEMOGLOBIN",
    "RBC COUNT",
    "SP. GRAVITY",
    "PCV",
    "MCV",
    "MCH",
    "MCHC",
    "R.D.W",
    "NEUTROPHILS",
    "LYMPHOCYTES",
    "EOSINOPHILS",
    "MONOCYTES",
    "BASOPHILS",
    "pH"
]


def clean_lines(text):

    return [
        re.sub(r"\s+", " ", line).strip()
        for line in text.replace("\xa0", " ").splitlines()
        if line.strip()
    ]


def identify_test_name(lines, index):

    context = " ".join(lines[max(0, index - 8):index])
    context = re.sub(r"\s+", " ", context).strip()

    for name in sorted(TEST_NAMES, key=len, reverse=True):

        pattern = re.escape(name) + r"\s*$"

        if re.search(pattern, context, re.IGNORECASE):
            return name

    return None


def extract_lab_results(text):

    results = []
    seen = set()

    lines = clean_lines(text)

    for i, line in enumerate(lines):

        if not re.fullmatch(r"\d+(?:\.\d+)?", line):
            continue

        test_name = identify_test_name(lines, i)

        if not test_name:
            continue

        reference_range = None

        for j in range(i + 1, min(len(lines), i + 4)):

            candidate = lines[j]

            if re.search(
                r"\d+(?:\.\d+)?\s*[-–]\s*\d+(?:\.\d+)?",
                candidate
            ):
                reference_range = candidate
                break

        if not reference_range:
            continue

        normalized_range = re.sub(
            r"\s+", "", reference_range.lower()
        )

        key = (
            test_name.lower(),
            line,
            normalized_range
        )

        if key not in seen:

            results.append({
                "test": test_name,
                "result": line,
                "reference_range": reference_range
            })

            seen.add(key)

    return results


def extract_patient_details(lines):

    details = {}

    for line in lines:

        patterns = {
            "name": r"(?:patient\s*)?name\s*[:\-]\s*(.+)",
            "age": r"age\s*[:\-]\s*(.+)",
            "gender": r"(?:gender|sex)\s*[:\-]\s*(.+)",
            "date": r"date\s*[:\-]\s*(.+)"
        }

        for field, pattern in patterns.items():

            match = re.search(pattern, line, re.IGNORECASE)

            if match:
                details[field] = match.group(1).strip()

    return details


def extract_prescription(text):

    lines = clean_lines(text)

    medications = []
    recommendations = []

    current_medication = None

    medicine_start_pattern = re.compile(
        r"^\s*(?:\d+[\).]\s*)?"
        r"(?:(?:TAB|TABLET|CAP|CAPSULE|SYRUP|INJ|INJECTION)\.?\s+)"
        r"(.+)$",
        re.IGNORECASE
    )

    numbered_pattern = re.compile(
        r"^\s*\d+\s*[\).]\s*(.+)$"
    )

    stop_pattern = re.compile(
        r"advice|recommendation|follow.?up|disclaimer|"
        r"signature|doctor|next visit",
        re.IGNORECASE
    )

    for line in lines:

        if stop_pattern.search(line):
            if current_medication:
                medications.append(current_medication)
                current_medication = None

            recommendations.append(line)
            continue

        numbered_match = numbered_pattern.match(line)
        medicine_match = medicine_start_pattern.match(line)

        if numbered_match or medicine_match:

            if current_medication:
                medications.append(current_medication)

            name = (
                numbered_match.group(1)
                if numbered_match
                else medicine_match.group(1)
            )

            current_medication = {
                "name": name.strip(),
                "instructions": []
            }

        elif current_medication:

            current_medication["instructions"].append(line)

    if current_medication:
        medications.append(current_medication)

    if not medications:

        for line in lines:

            if re.search(
                r"\b(mg|mcg|ml|tablet|capsule|daily|twice|"
                r"morning|night|before food|after food|days)\b",
                line,
                re.IGNORECASE
            ):

                medications.append({
                    "name": "Medicine details not confidently identified",
                    "instructions": [line]
                })

    return medications, recommendations


def extract_copd_information(lines):

    findings = []
    risk_score = None
    risk_category = None
    report_name = None
    disclaimer = None

    for line in lines:

        if "COPD Risk Assessment" in line:
            report_name = "COPD Risk Assessment"

        score = re.search(
            r"(low|moderate|high)\s+risk\s*\((\d+(?:\.\d+)?)%\)",
            line,
            re.IGNORECASE
        )

        if score:

            risk_category = score.group(1).capitalize() + " risk"
            risk_score = score.group(2) + "%"
            findings.append(line)

        if "DISCLAIMER" in line.upper():
            disclaimer = line

    return {
        "report_name": report_name,
        "risk_score": risk_score,
        "risk_category": risk_category,
        "findings": findings,
        "disclaimer": disclaimer
    }


def extract_medical_information(text, category):

    lines = clean_lines(text)

    information = {
        "document_type": category,
        "patient_details": extract_patient_details(lines),
        "findings": [],
        "measurements": [],
        "medications": [],
        "recommendations": [],
        "raw_text": text
    }

    category_lower = category.lower()

    if "lab" in category_lower:

        information["measurements"] = extract_lab_results(text)

        for line in lines:

            if re.search(
                r"\b(high|low|abnormal|critical)\b",
                line,
                re.IGNORECASE
            ):
                information["findings"].append(line)

    elif "prescription" in category_lower:

        medications, recommendations = extract_prescription(text)

        information["medications"] = medications
        information["recommendations"] = recommendations

    elif "copd" in category_lower:

        copd = extract_copd_information(lines)

        information.update(copd)

    information["readable_report"] = (
        "MEDICAL DOCUMENT\n"
        "Document type: " + str(category) +
        "\n\nSTRUCTURED INFORMATION:\n" +
        str(information) +
        "\n\nORIGINAL EXTRACTED TEXT:\n" +
        text
    )

    return information
