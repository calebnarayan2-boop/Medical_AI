
def extract_medical_information(text, category):

    lines = [
        line.strip().replace("\xa0", " ")
        for line in text.splitlines()
        if line.strip()
    ]

    information = {
        "document_type": category,
        "patient_details": {},
        "findings": [],
        "measurements": [],
        "medications": [],
        "recommendations": [],
        "raw_text": text
    }

    # LAB REPORT EXTRACTION

    if category == "Lab Reports":

        information["measurements"] = extract_lab_results(text)

        for line in lines:
            if re.search(r"\b(high|low|abnormal|critical)\b", line, re.I):
                information["findings"].append(line)

    # PRESCRIPTION EXTRACTION

    elif category == "Prescriptions":

        current_medication = None

        for line in lines:

            patient = re.search(
                r"patient\s*(?:name)?\s*[:\-]\s*(.+)",
                line,
                re.I
            )

            if patient:
                information["patient_details"]["name"] = patient.group(1)

            date = re.search(
                r"date\s*[:\-]\s*(.+)",
                line,
                re.I
            )

            if date:
                information["patient_details"]["date"] = date.group(1)

            if re.search(
                r"\b(advice|recommendation|follow.?up)\b",
                line,
                re.I
            ):
                information["recommendations"].append(line)

            medicine_start = re.search(
                r"^\s*(?:\d+[\).]\s*)?(?:(?:TAB|CAP|SYRUP|INJ)\.?\s+)?([A-Z][A-Za-z0-9\-]*(?:\s+[A-Za-z0-9\-]+){0,5})",
                line
            )

            if medicine_start and re.match(r"^\s*\d+[\).]", line):

                if current_medication:
                    information["medications"].append(current_medication)

                current_medication = {
                    "name": medicine_start.group(1).strip(),
                    "instructions": []
                }

            elif current_medication:

                current_medication["instructions"].append(line)

        if current_medication:
            information["medications"].append(current_medication)

    # COPD RISK ASSESSMENT EXTRACTION

    elif "COPD" in category.upper():

        for line in lines:

            score = re.search(
                r"(low|moderate|high)\s+risk\s*\((\d+(?:\.\d+)?)%\)",
                line,
                re.I
            )

            if score:
                information["findings"].append(line)
                information["risk_category"] = score.group(1).capitalize() + " risk"
                information["risk_score"] = score.group(2) + "%"

    # PRESERVE ORIGINAL DOCUMENT TEXT

    information["readable_report"] = (
        "Document type: " + str(category) +
        "\n\nExtracted information:\n" +
        str(information) +
        "\n\nOriginal document text:\n" +
        text
    )

    return information
