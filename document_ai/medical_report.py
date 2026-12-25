
from datetime import datetime


def generate_readable_report(information):

    measurements = information.get("interpretation", [])

    normal = []
    high = []
    low = []
    unavailable = []

    for item in measurements:

        status = item.get("status", "").lower()

        if status == "normal":
            normal.append(item)

        elif status == "high":
            high.append(item)

        elif status == "low":
            low.append(item)

        else:
            unavailable.append(item)

    total = len(measurements)

    report = []

    report.append("MEDICAL LABORATORY REPORT")
    report.append("=" * 45)

    report.append(
        f"Generated on: {datetime.now().strftime('%d-%m-%Y %H:%M')}"
    )

    report.append("")
    report.append("1. REPORT OVERVIEW")
    report.append("-" * 30)

    report.append(f"Total measurements analysed: {total}")
    report.append(f"Normal results: {len(normal)}")
    report.append(f"High results: {len(high)}")
    report.append(f"Low results: {len(low)}")
    report.append(f"Reference range unavailable: {len(unavailable)}")

    report.append("")
    report.append("2. RESULTS REQUIRING ATTENTION")
    report.append("-" * 30)

    if not high and not low:
        report.append("No high or low results were identified.")

    for item in high + low:

        report.append("")
        report.append(f"Test: {item.get('test', 'Unknown')}")
        report.append(f"Result: {item.get('result', 'N/A')}")
        report.append(
            f"Reference range: {item.get('reference_range', 'N/A')}"
        )
        report.append(f"Status: {item.get('status', 'Unknown')}")
        report.append(
            f"Explanation: {item.get('explanation', 'No explanation available.')}"
        )

    report.append("")
    report.append("3. NORMAL RESULTS")
    report.append("-" * 30)

    if normal:
        for item in normal:
            report.append(
                f"- {item.get('test', 'Unknown')}: "
                f"{item.get('result', 'N/A')} "
                f"({item.get('status', 'Normal')})"
            )
    else:
        report.append("No normal results available.")

    report.append("")
    report.append("4. RESULTS WITHOUT REFERENCE RANGES")
    report.append("-" * 30)

    if unavailable:
        for item in unavailable:
            report.append(
                f"- {item.get('test', 'Unknown')}: "
                f"{item.get('result', 'N/A')}"
            )
    else:
        report.append("All results had reference ranges available.")

    report.append("")
    report.append("5. MEDICAL DISCLAIMER")
    report.append("-" * 30)

    report.append(
        "This report is automatically generated from the uploaded "
        "laboratory document. High and low flags are based on the "
        "reference ranges provided in that document. They do not "
        "establish a diagnosis. Results should be reviewed by a "
        "qualified healthcare professional in the context of the "
        "patient's history and clinical findings."
    )

    return "\n".join(report)
