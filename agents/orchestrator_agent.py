
from agents.communication_agent import CommunicationAgent
from agents.root_cause_agent import RootCauseAgent


communication_agent = CommunicationAgent()


def process_and_notify_idoc(idoc):

    # Step 1: Run Root Cause Analysis Agent
    initial_state = {
        "idoc_number": idoc.get("idoc_number"),
        "idoc_type": idoc.get("idoc_type"),
        "status": idoc.get("status"),
        "error_message": idoc.get("error_message"),
        "retrieved_context": idoc.get("retrieved_context", ""),
        "analysis": ""
    }

    analysis_result = RootCauseAgent.analyse_failed_idoc(initial_state)
    print(analysis_result)
    root_cause_analysis = analysis_result["analysis"]

    # Step 2: Send email using Communication Agent
    email_result = communication_agent.send_idoc_email(
        idoc_details=idoc,
        root_cause_analysis=root_cause_analysis
    )
    print(email_result)
    # Step 3: Return workflow result
    return {
        "idoc_number": idoc.get("idoc_number"),
        "root_cause_analysis": root_cause_analysis,
        "email_notification": email_result
    }
