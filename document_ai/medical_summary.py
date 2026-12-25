
def explain_test(test):

    explanations = {
        "PCV": "Measures the proportion of blood volume occupied by red blood cells.",
        "HAEMOGLOBIN": "Measures the oxygen-carrying protein in red blood cells.",
        "R.D.W": "Measures variation in red blood cell size.",
        "RBC COUNT": "Measures the number of red blood cells.",
        "UREA": "Measures a waste product commonly assessed in kidney function testing.",
        "CREATININE": "Measures a waste product used to assess kidney function.",
        "GLUCOSE": "Measures the amount of glucose in the blood.",
        "HBA1C": "Estimates average blood glucose over approximately two to three months.",
        "TRIGLYCERIDES": "Measures a type of fat present in the blood.",
        "CHOLESTEROL": "Measures cholesterol levels in the blood.",
        "VLDL": "Measures a type of lipoprotein that carries triglycerides.",
        "LDL": "Measures low-density lipoprotein cholesterol.",
        "HDL": "Measures high-density lipoprotein cholesterol."
    }

    test = test.upper()

    for key, explanation in explanations.items():
        if key in test:
            return explanation

    return "Measures a specific component or function of the body."


def generate_medical_summary(measurements):

    summary = {
        "total_tests": len(measurements),
        "normal": 0,
        "high": 0,
        "low": 0,
        "unavailable": 0
    }

    abnormal_measurements = []

    for item in measurements:

        status = item.get("status", "").lower()

        if status == "normal":
            summary["normal"] += 1

        elif status == "high":
            summary["high"] += 1

        elif status == "low":
            summary["low"] += 1

        else:
            summary["unavailable"] += 1

        if status in ["high", "low"]:

            abnormal_measurements.append({
                "test": item.get("test", ""),
                "result": item.get("result", ""),
                "reference_range": item.get("reference_range", ""),
                "status": item.get("status", ""),
                "explanation": explain_test(
                    item.get("test", "")
                )
            })

    return {
        "summary": summary,
        "abnormal_measurements": abnormal_measurements
    }
