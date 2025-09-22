

from langchain.tools import Tool

def notification_generator(slot_details):
    if isinstance(slot_details, list):
        slot_details = slot_details[0]  # Use selected slot
    if "error" in slot_details:
        return {"sms": "No appointment booked.", "email": "No appointment booked."}
    
    doctor = slot_details['appointment'].split(',')[0].replace('Dr. ', '')
    start_time = slot_details['appointment'].split(', ')[2].split(' on ')[0]
    date = slot_details['appointment'].split(' on ')[1]
    branch_name = slot_details['location'].split(',')[0]
    branch_address = slot_details['location']
    
    sms = f"Dear Patient, your appointment with Dr. {doctor} at {start_time} on {date} at {branch_name} is confirmed."
    email = f"Dear Patient,\nYour appointment with Dr. {doctor} at {start_time} on {date} at {branch_name} ({branch_address}) is confirmed."
    
    instructions = []
    if slot_details.get('type'):
        sms += f" {'Arrive 15 minutes early.' if slot_details['type'] == 'In-person' else 'Check email for Zoom link.'}"
        email += f"\nType: {slot_details['type']}."
        instructions.append("Bring insurance card." if slot_details['type'] == 'In-person' else "Ensure stable internet.")
    if slot_details.get('insurance'):
        instructions.append("Bring insurance card." if slot_details['insurance'] else "Payment required at visit.")
    if instructions:
        email += f"\nInstructions: {' '.join(instructions)}"
    else:
        sms += " Arrive 15 minutes early."
        email += "\nInstructions: Arrive 15 minutes early."
    
    return {
        "sms": sms,
        "email": email
    }

notification_generator_tool = Tool(
    name="NotificationGenerator",
    func=notification_generator,
    description="Generates booking confirmation and notification messages."
)