
"""
Hybrid customer information extraction.

Python handles financial numbers, currency conversion,
and property-location extraction.

Ollama extracts optional employment information.
"""

import re

from langchain_ollama import ChatOllama

from lap_eligibility_agent.services.config import get_settings
from lap_eligibility_agent.services.schemas import CustomerDetails


AMOUNT_PATTERN = (
    r"(?:₹\s*|rs\.?\s*)?"
    r"(\d+(?:,\d{3})*(?:\.\d+)?)"
    r"\s*(crores?|cr|lakhs?|lacs?|l|thousands?|k)?"
)


def convert_to_inr(number: str, unit: str | None) -> float:
    """Convert an Indian currency amount into INR."""

    value = float(number.replace(",", ""))

    if not unit:
        return value

    unit = unit.lower()

    if unit in ("crore", "crores", "cr"):
        return value * 10_000_000

    if unit in ("lakh", "lakhs", "lac", "lacs", "l"):
        return value * 100_000

    if unit in ("thousand", "thousands", "k"):
        return value * 1_000

    return value


def find_amount(message: str, patterns: list[str]) -> float | None:
    """Find an amount following one of the supplied field descriptions."""

    for cue in patterns:
        pattern = re.compile(
            cue + r"[^0-9.;]{0,35}" + AMOUNT_PATTERN,
            re.IGNORECASE,
        )

        match = pattern.search(message)

        if match:
            return convert_to_inr(match.group(1), match.group(2))

    return None


def find_existing_emi(message: str) -> float | None:
    """Extract existing EMI when the amount appears before or after its description."""

    before_patterns = [
        AMOUNT_PATTERN
        + r"\s*(?:rupees?)?\s+"
        + r"(?:in|as|towards|for)\s+(?:my\s+)?"
        + r"existing\s+(?:monthly\s+)?emis?\b",

        AMOUNT_PATTERN
        + r"\s+(?:of\s+)?"
        + r"(?:rupees?\s+)?"
        + r"(?:is\s+)?"
        + r"my\s+existing\s+(?:monthly\s+)?emis?\b",
    ]

    for pattern in before_patterns:
        match = re.search(pattern, message, re.IGNORECASE)

        if match:
            return convert_to_inr(match.group(1), match.group(2))

    after_patterns = [
        r"\bexisting\s+(?:monthly\s+)?emis?",
        r"\bcurrent\s+emis?",
        r"\bexisting\s+loan\s+emis?",
    ]

    for cue in after_patterns:
        pattern = re.compile(
            cue + r"[^0-9.;]{0,35}" + AMOUNT_PATTERN,
            re.IGNORECASE,
        )

        match = pattern.search(message)

        if match:
            return convert_to_inr(match.group(1), match.group(2))

    return None


def extract_property_location(message: str) -> str | None:
    """Extract a property location when explicitly stated."""

    patterns = [
        r"\bproperty\b.{0,120}?\b(?:in|at)\s+"
        r"([A-Z][A-Za-z]+(?:[\s-]+[A-Z][A-Za-z]+){0,3})\b",

        r"\bproperty\s+(?:is\s+)?"
        r"(?:located|situated)\s+(?:in|at)\s+"
        r"([A-Z][A-Za-z]+(?:[\s-]+[A-Z][A-Za-z]+){0,3})\b",
    ]

    for pattern in patterns:
        match = re.search(pattern, message)

        if match:
            return match.group(1).strip()

    return None


def extract_financial_details(message: str) -> dict:
    """Extract required financial details deterministically."""

    income = find_amount(
        message,
        [
            r"monthly\s+(?:take[- ]home\s+)?income",
            r"take[- ]home\s+income",
            r"monthly\s+salary",
            r"earn(?:s|ing)?",
        ],
    )

    existing_emi = find_existing_emi(message)

    # Explicit statements that the applicant has no existing EMIs
    # mean zero, not missing information.
    if existing_emi is None:
        no_emi_phrases = [
            r"\bno\s+(?:other\s+)?existing\s+(?:monthly\s+)?emis?\b",
            r"\bno\s+current\s+(?:monthly\s+)?emis?\b",
            r"\bno\s+emis?\b",
            r"\bno\s+existing\s+loans\b",
            r"\bno\s+other\s+loan\s+obligations\b",
            r"\bdo\s+not\s+have\s+any\s+(?:existing\s+)?(?:monthly\s+)?emis?\b",
        ]

        if any(
            re.search(pattern, message, re.IGNORECASE)
            for pattern in no_emi_phrases
        ):
            existing_emi = 0.0

    property_value = find_amount(
        message,
        [
            r"property\s+(?:is\s+)?(?:worth|value|valued\s+at)",
            r"property\s+cost",
            r"property\s+valuation",
        ],
    )

    requested_loan = find_amount(
        message,
        [
            r"loan\s+(?:amount|of)",
            r"need\s+(?:a\s+)?(?:loan\s+)?(?:of\s+)?",
            r"want\s+(?:a\s+)?(?:loan\s+)?(?:of\s+)?",
            r"request(?:ing)?\s+(?:a\s+)?(?:loan\s+)?(?:of\s+)?",
            r"borrow\s+",
        ],
    )

    tenure_match = re.search(
        r"(?:for|tenure\s+(?:of)?|period\s+of)\s*(\d+)\s*years?",
        message,
        re.IGNORECASE,
    )

    if not tenure_match:
        tenure_match = re.search(
            r"(\d+)\s*[- ]year\s+(?:loan|tenure|term)",
            message,
            re.IGNORECASE,
        )

    age_patterns = [
        r"(?:age\s*(?:is|of)?\s*|aged\s*)(\d{1,2})\b",
        r"\b(\d{1,2})\s+years?\s+old\b",
        r"\b(\d{1,2})\s*[- ]years?\s*[- ]old\b",
    ]

    current_age = None

    for pattern in age_patterns:
        age_match = re.search(pattern, message, re.IGNORECASE)

        if age_match:
            current_age = int(age_match.group(1))
            break

    rate_match = re.search(
        r"(?:interest\s+rate|rate\s+of\s+interest)"
        r"\s*(?:is|of)?\s*(\d+(?:\.\d+)?)\s*%",
        message,
        re.IGNORECASE,
    )

    return {
        "monthly_income": income,
        "existing_emi": existing_emi,
        "property_value": property_value,
        "requested_loan": requested_loan,
        "tenure_years": (
            int(tenure_match.group(1)) if tenure_match else None
        ),
        "current_age": current_age,
        "annual_interest_rate": (
            float(rate_match.group(1)) if rate_match else None
        ),
    }


def extract_customer_details(
    message: str,
    callbacks=None,
) -> CustomerDetails:
    """
    Extract customer details.

    Financial fields and property location are extracted using Python.
    Ollama extracts only optional employment information.

    Optional callbacks track actual LLM invocations.
    """

    if not message or not message.strip():
        raise ValueError("Customer message cannot be empty.")

    financial = extract_financial_details(message)

    property_location = extract_property_location(message)

    settings = get_settings()

    model = ChatOllama(
        model=settings.ollama_model,
        base_url=settings.ollama_base_url,
        temperature=0,
        num_predict=100,
    )

    optional_model = model.with_structured_output(
        CustomerDetails,
        method="json_schema",
    )

    optional_prompt = f"""
Extract only the applicant's employment_type.

Do not extract financial amounts, property values,
property locations, or any other information.

Return null if employment type is not explicitly mentioned.

Message:
{message}
"""

    optional_details = optional_model.invoke(
        optional_prompt,
        config={"callbacks": callbacks} if callbacks else None,
    )

    return CustomerDetails(
        **financial,
        employment_type=optional_details.employment_type,
        property_location=property_location,
    )
