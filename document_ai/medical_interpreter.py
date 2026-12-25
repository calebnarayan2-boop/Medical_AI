
import re


def interpret_measurements(measurements):

    interpreted = []

    for item in measurements:

        test = item["test"]
        result = item["result"]
        reference = item["reference_range"]

        try:
            value = float(result)
        except (ValueError, TypeError):
            continue

        match = re.search(
            r"(-?\d+(?:\.\d+)?)\s*[-–]\s*(-?\d+(?:\.\d+)?)",
            reference
        )

        if not match:
            status = "Reference range unavailable"
            lower = None
            upper = None

        else:
            lower = float(match.group(1))
            upper = float(match.group(2))

            if value < lower:
                status = "Low"
            elif value > upper:
                status = "High"
            else:
                status = "Normal"

        interpreted.append({
            "test": test,
            "result": result,
            "reference_range": reference,
            "status": status
        })

    return interpreted
