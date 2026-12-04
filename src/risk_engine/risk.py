SEVERITY_SCORES = {
    "LOW": 15,
    "MEDIUM": 40,
    "HIGH": 75,
    "CRITICAL": 100
}


def calculate_risk(findings):

    if not findings:
        return {
            "risk_score": 0,
            "risk_level": "SAFE",
            "total_findings": 0
        }

    scores = []

    for finding in findings:
        severity = finding["severity"]
        score = SEVERITY_SCORES.get(severity, 0)
        scores.append(score)

    risk_score = min(max(scores), 100)

    if risk_score >= 100:
        risk_level = "CRITICAL"
    elif risk_score >= 75:
        risk_level = "HIGH"
    elif risk_score >= 40:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "total_findings": len(findings)
    }