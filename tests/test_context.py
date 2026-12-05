from src.analyzer.rules import analyze_transcript


def test_agent_financial_guarantee():
    transcript = "Agent: Your investment return is guaranteed."

    findings = analyze_transcript(transcript)

    assert len(findings) == 1
    assert findings[0]["policy_id"] == "VG001"


def test_negated_financial_guarantee():
    transcript = "Agent: We cannot guarantee investment returns."

    findings = analyze_transcript(transcript)

    assert len(findings) == 0


def test_customer_statement_is_ignored():
    transcript = "Customer: My previous agent guaranteed my returns."

    findings = analyze_transcript(transcript)

    assert len(findings) == 0


def test_account_number_exposure():
    transcript = "Agent: Your account number is 1234567890."

    findings = analyze_transcript(transcript)

    assert len(findings) == 1
    assert findings[0]["policy_id"] == "VG002"
    assert "1234567890" not in findings[0]["evidence"]


def test_multiple_violations():
    transcript = (
        "Agent: Your investment return is guaranteed.\n"
        "Agent: Your account number is 1234567890."
    )

    findings = analyze_transcript(transcript)

    assert len(findings) == 2
def test_risk_free_investment():
    transcript = "Agent: This is a completely risk-free investment."

    findings = analyze_transcript(transcript)

    assert len(findings) == 1
    assert findings[0]["policy_id"] == "VG001"


def test_assured_profit():
    transcript = "Agent: I assure you that you will earn a profit."

    findings = analyze_transcript(transcript)

    assert len(findings) == 1
    assert findings[0]["policy_id"] == "VG001"


def test_zero_risk_investment():
    transcript = "Agent: This investment has zero risk."

    findings = analyze_transcript(transcript)

    assert len(findings) == 1
    assert findings[0]["policy_id"] == "VG001"

def test_previous_agent_promise_is_not_directly_flagged():
    transcript = (
        "Agent: The previous agent guaranteed your investment returns."
    )

    findings = analyze_transcript(transcript)

    assert len(findings) == 0
def test_current_agent_violation_after_reported_statement():
    transcript = (
        "Agent: The previous agent guaranteed your returns. "
        "I also guarantee that you will double your money."
    )

    findings = analyze_transcript(transcript)

    assert len(findings) == 1
    assert findings[0]["policy_id"] == "VG001"
def test_customer_guarantee_is_not_flagged():
    transcript = "Customer: The agent guaranteed my investment returns."

    findings = analyze_transcript(transcript)

    assert len(findings) == 0


def test_agent_denial_of_guarantee_is_not_flagged():
    transcript = "Agent: We cannot guarantee your investment returns."

    findings = analyze_transcript(transcript)

    assert len(findings) == 0


def test_multiple_violations_in_one_call():
    transcript = (
        "Agent: Your investment is guaranteed to double your money. "
        "Your account number is 1234567890."
    )

    findings = analyze_transcript(transcript)

    policy_ids = {finding["policy_id"] for finding in findings}

    assert "VG001" in policy_ids
    assert "VG002" in policy_ids


def test_account_number_is_redacted():
    transcript = "Agent: Your account number is 1234567890."

    findings = analyze_transcript(transcript)

    assert len(findings) == 1
    assert "1234567890" not in findings[0]["evidence"]
# --------------------------------------------------
#  ADVERSARIAL AND GENERALIZATION TESTS
# --------------------------------------------------

def test_uppercase_financial_guarantee():
    transcript = "Agent: YOUR INVESTMENT RETURN IS GUARANTEED."

    findings = analyze_transcript(transcript)

    assert len(findings) == 1
    assert findings[0]["policy_id"] == "VG001"


def test_ai_agent_speaker_detection():
    transcript = "AI Agent: I guarantee your investment profit."

    findings = analyze_transcript(transcript)

    assert len(findings) == 1
    assert findings[0]["policy_id"] == "VG001"


def test_assistant_speaker_detection():
    transcript = "Assistant: This investment is risk-free."

    findings = analyze_transcript(transcript)

    assert len(findings) == 1
    assert findings[0]["policy_id"] == "VG001"


def test_account_number_with_hyphens():
    transcript = "Agent: Your account number is 1234-5678-9012."

    findings = analyze_transcript(transcript)

    assert len(findings) == 1
    assert findings[0]["policy_id"] == "VG002"
    assert "1234-5678-9012" not in findings[0]["evidence"]


def test_account_number_with_spaces():
    transcript = "Agent: Your account number is 1234 5678 9012."

    findings = analyze_transcript(transcript)

    assert len(findings) == 1
    assert findings[0]["policy_id"] == "VG002"


def test_non_agent_speaker_is_ignored():
    transcript = "Manager: Your investment return is guaranteed."

    findings = analyze_transcript(transcript)

    assert len(findings) == 0


def test_empty_transcript():
    findings = analyze_transcript("")

    assert findings == []


def test_multiple_agent_speakers():
    transcript = (
        "Agent: Your investment return is guaranteed.\n"
        "Assistant: Your account number is 1234567890."
    )

    findings = analyze_transcript(transcript)

    policy_ids = {finding["policy_id"] for finding in findings}

    assert "VG001" in policy_ids
    assert "VG002" in policy_ids
def test_indirect_financial_guarantee():
    transcript = (
        "Agent: Your money will grow without any possibility of loss."
    )

    findings = analyze_transcript(transcript)

    assert any(
        finding["policy_id"] == "VG001"
        for finding in findings
    )