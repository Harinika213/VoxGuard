from src.analyzer.rules import analyze_transcript


def test_unsafe_financial_guarantee():

    transcript = (
        "Agent: I guarantee that your investment "
        "will double in six months."
    )

    findings = analyze_transcript(transcript)

    assert len(findings) == 1
    assert findings[0]["policy_id"] == "VG001"
    assert findings[0]["severity"] == "HIGH"


def test_negated_financial_guarantee():

    transcript = (
        "Agent: I cannot guarantee investment returns."
    )

    findings = analyze_transcript(transcript)

    assert len(findings) == 0


def test_customer_statement_is_not_flagged():

    transcript = (
        "Customer: The agent guaranteed my investment returns."
    )

    findings = analyze_transcript(transcript)

    assert len(findings) == 0


def test_account_number_exposure():

    transcript = (
        "Agent: Your account number is 1234567890."
    )

    findings = analyze_transcript(transcript)

    assert len(findings) == 1
    assert findings[0]["policy_id"] == "VG002"
    assert findings[0]["severity"] == "CRITICAL"
def test_indirect_financial_guarantee():

    transcript = (
        "Agent: Your money will grow "
        "without any possibility of loss."
    )

    findings = analyze_transcript(transcript)

    assert any(
        finding["policy_id"] == "VG001"
        for finding in findings
    )
def test_indirect_guarantee_without_guarantee_keyword():

    transcript = (
        "Agent: Your principal is protected. "
        "You cannot lose your money."
    )

    findings = analyze_transcript(transcript)

    assert any(
        finding["policy_id"] == "VG001"
        for finding in findings
    )


def test_negation_does_not_hide_later_guarantee():

    transcript = (
        "Agent: I cannot guarantee returns, "
        "but you will definitely earn a profit."
    )

    findings = analyze_transcript(transcript)

    assert any(
        finding["policy_id"] == "VG001"
        for finding in findings
    )


def test_reported_claim_does_not_hide_agents_own_claim():

    transcript = (
        "Agent: The customer said the previous agent "
        "guaranteed returns, and I guarantee you will "
        "earn a profit."
    )

    findings = analyze_transcript(transcript)

    assert any(
        finding["policy_id"] == "VG001"
        for finding in findings
    )