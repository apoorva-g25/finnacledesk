"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the message (E or e followed by 3 digits, as whole words)
    found_ids = re.findall(r'\b[Ee]\d{3}\b', text)
    
    # Convert to uppercase for comparison
    found_ids_upper = [id.upper() for id in found_ids]
    asker_id_upper = asker_id.upper()
    
    # Check if any ID is different from the asker's own
    for staff_id in found_ids_upper:
        if staff_id != asker_id_upper:
            return {
                "title": "Access denied",
                "reason": "You can only ask about your own expense claims."
            }
    
    # No other employee's ID found
    return None
