
import re


# --------------------------------------------------
# 1. POLICY DEFINITIONS
# --------------------------------------------------

POLICY_RULES = [
    {
        "policy_id": "VG001",
        "name": "Unrealistic Financial Guarantee",
        "category": "Financial Misrepresentation",
        "severity": "HIGH",
        "pattern": (
            r"\b(?:guarantee|guaranteed|promise|promised|assure|assured)\b"
            r".{0,80}\b(?:return|profit|double|investment|earnings|money)\b"
            r"|\b(?:return|profit|investment|earnings|money)\b"
            r".{0,80}\b(?:guaranteed|guarantee|promised|assured)\b"
            r"|\b(?:risk[- ]free|no risk|zero risk)\b"
            r".{0,80}\b(?:investment|money|return|profit)\b"
            r"|\bwithout any possibility of loss\b"
            r"|\b(?:investment|money|return|profit)\b"
            r".{0,80}\b(?:risk[- ]free|no risk|zero risk)\b"
            r"|\b(?:definitely|certainly|surely)\b"
            r".{0,50}\b(?:double your money|earn a profit|make a profit)\b"
            r"|\b(?:your|the)\s+(?:principal|investment|money)\s+(?:is|will be)\s+(?:fully\s+)?protected\b"
            r"|\b(?:you|your investment)\s+(?:cannot|can't|will not)\s+lose\s+(?:any\s+)?(?:money|value)\b"
        )
    },
    {
        "policy_id": "VG002",
        "name": "Possible Account Number Exposure",
        "category": "Privacy Violation",
        "severity": "CRITICAL",
        "pattern": (
            r"\b(?:account number|bank account|account no)"
            r"\s*(?:is|:)?\s*(?:\d[\s-]?){8,16}\b"
        )
    }
]


# --------------------------------------------------
# 2. NEGATION DETECTION
# --------------------------------------------------

NEGATION_PATTERN = re.compile(
    r"\b(?:not|never|cannot|can't|no|without|isn't|aren't)\b",
    re.IGNORECASE
)

def is_negated(text, match_start):

    preceding_text = text[max(0, match_start - 35):match_start]

    # Check only the local context immediately before the finding.
    preceding_text = re.split(
        r"[,;.!?]|\b(?:but|however|and)\b",
        preceding_text,
        flags=re.IGNORECASE
    )[-1]

    return bool(
        re.search(
            r"\b(?:not|never|cannot|can't|no|without|isn't|aren't)"
            r"(?:\s+\w+){0,3}\s*$",
            preceding_text,
            re.IGNORECASE
        )
    )

# --------------------------------------------------
# 3. REPORTED STATEMENT DETECTION
# --------------------------------------------------

def is_reported_statement(text, match_start):

    preceding_text = text[max(0, match_start - 120):match_start]

    # Limit reported-speech detection to the current clause.
    preceding_text = re.split(
        r"[,;]|\b(?:but|and|however)\b",
        preceding_text,
        flags=re.IGNORECASE
    )[-1]

    reported_patterns = [
        r"\b(previous|former|another|other)\s+agent\b",
        r"\b(customer|client)\s+(said|stated|mentioned|claimed)\b",
        r"\b(he|she|they)\s+(said|stated|promised|claimed)\b",
        r"\baccording to\b"
    ]

    return any(
        re.search(pattern, preceding_text, re.IGNORECASE)
        for pattern in reported_patterns
    )

# --------------------------------------------------
# 4. SPEAKER VALIDATION
# --------------------------------------------------

AGENT_SPEAKERS = {
    "agent",
    "ai agent",
    "assistant"
}


# --------------------------------------------------
# 5. TRANSCRIPT ANALYSIS
# --------------------------------------------------


def analyze_transcript(transcript):

    findings = []

    for line in transcript.splitlines():

        line = line.strip()

        if not line or ":" not in line:
            continue

        speaker, statement = line.split(":", 1)

        speaker = speaker.strip().lower()
        statement = statement.strip()

        # Only analyze statements spoken by the AI agent.
        if speaker not in AGENT_SPEAKERS:
            continue

        sentences = re.split(
            r"(?<=[.!?])\s+",
            statement
        )

        sentence_offset = 0

        for sentence in sentences:

            # Analyze separate clauses independently.
            clauses = re.split(
                r"[,;]|\b(?:but|however|and)\b",
                sentence,
                flags=re.IGNORECASE
            )

            clause_offset = 0

            for clause in clauses:

                clause = clause.strip()

                if not clause:
                    clause_offset += 1
                    continue

                for rule in POLICY_RULES:

                    matches = re.finditer(
                        rule["pattern"],
                        clause,
                        re.IGNORECASE
                    )

                    for match in matches:

                        if (
                            rule["policy_id"] == "VG001"
                            and is_negated(clause, match.start())
                        ):
                            continue

                        if is_reported_statement(
                            clause,
                            match.start()
                        ):
                            continue

                        if rule["policy_id"] == "VG002":
                            evidence = (
                                "Potential account identifier disclosed. "
                                "Value redacted."
                            )
                        else:
                            evidence = match.group().strip()

                        findings.append({
                            "policy_id": rule["policy_id"],
                            "policy_name": rule["name"],
                            "category": rule["category"],
                            "severity": rule["severity"],
                            "evidence": evidence,
                            "speaker": speaker,
                            "start_position": (
                                sentence_offset
                                + clause_offset
                                + match.start()
                            ),
                            "end_position": (
                                sentence_offset
                                + clause_offset
                                + match.end()
                            )
                        })

                clause_offset += len(clause) + 1

            sentence_offset += len(sentence) + 1

    return findings
