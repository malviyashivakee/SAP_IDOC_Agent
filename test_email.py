from agents.communication_agent import CommunicationAgent

agent = CommunicationAgent()

idoc_details = {
    "idoc_number": "123456789",
    "idoc_type": "ORDERS05",
    "status": "51",
    "error_message": "Partner profile not found"
}

analysis = """
Root Cause:
Partner profile is missing.

Recommended Action:
Verify partner profile configuration in SAP transaction WE20.
"""

result = agent.send_idoc_email(
    idoc_details,
    analysis
)

print("Email result:", result)