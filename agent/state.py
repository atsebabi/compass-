from typing import TypedDict


class AgentState(TypedDict):
    user_input: str
    extracted_facts: dict
    programs_checked: list
    eligible_programs: list
    action_steps: list
    reasoning_trace: list
    final_packet: dict
    application_drafts: dict    # pre-filled form fields per program_id
