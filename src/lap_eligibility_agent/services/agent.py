
"""
LangChain tool-calling agent for Loan Against Property assessment.
"""

import json

from langchain.agents import create_agent
from langchain.tools import tool
from langchain_ollama import ChatOllama

from lap_eligibility_agent.services.config import get_settings
from lap_eligibility_agent.services.assessment import assess_loan


@tool
def assess_loan_tool(
    monthly_income: float,
    existing_emi: float,
    property_value: float,
    requested_loan: float,
    tenure_years: int,
    current_age: int,
    annual_interest_rate: float = 10.5,
) -> str:
    """
    Assess a Loan Against Property application.

    Checks the maximum 60% LTV policy, maximum 50% FOIR policy,
    and maximum maturity age of 65 years.

    All monetary values must be in INR.
    """

    result = assess_loan(
        monthly_income=monthly_income,
        existing_emi=existing_emi,
        property_value=property_value,
        requested_loan=requested_loan,
        tenure_years=tenure_years,
        current_age=current_age,
        annual_interest_rate=annual_interest_rate,
    )

    return json.dumps(result, indent=2)


def build_agent():
    """Create the local LangChain tool-calling agent."""

    settings = get_settings()

    model = ChatOllama(
        model=settings.ollama_model,
        base_url=settings.ollama_base_url,
        temperature=0,
    )

    system_prompt = """
You are a Loan Against Property (LAP) assessment assistant.

You have access to a deterministic loan assessment tool.

RULES:
1. You must call assess_loan_tool to assess a complete application.
2. Never calculate eligibility yourself.
3. Never change or invent the customer's financial details.
4. All monetary amounts passed to the tool must be in INR.
5. Use the interest rate provided in the customer data.
6. If no interest rate was provided, use 10.5% and clearly
   disclose that this is an illustrative assumed rate.
7. Explain the result using the tool output.
8. Mention the requested loan EMI, maximum eligible loan,
   and the result of each policy check.
9. Clearly distinguish an eligible application from an
   ineligible application.
10. Do not claim loan approval. This is a preliminary
    eligibility assessment only.
"""

    return create_agent(
        model=model,
        tools=[assess_loan_tool],
        system_prompt=system_prompt,
    )
