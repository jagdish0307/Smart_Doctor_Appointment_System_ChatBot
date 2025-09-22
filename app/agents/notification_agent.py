from langchain_core.runnables import RunnableLambda
from app.tools.notification_generator import notification_generator_tool
import json

def create_notification_agent():
    def run_notification_generator(input_str):
        try:
            input_dict = json.loads(input_str) if isinstance(input_str, str) else input_str
            if not isinstance(input_dict, dict):
                print(f"Error: Expected dictionary, got {type(input_dict)}: {input_dict}")
                return {"error": "Invalid input: Expected dictionary"}
            
            if "error" in input_dict:
                print(f"Error: Scheduling failed: {input_dict['error']}")
                return {"error": f"Cannot generate notification due to scheduling error: {input_dict['error']}"}
            
            slot_details = {
                "doctor": input_dict.get("appointment", "").split(",")[0].replace("Dr. ", ""),
                "start_time": input_dict.get("appointment", "").split(",")[2].strip().split(" on ")[0],
                "date": input_dict.get("appointment", "").split(" on ")[1] if "on" in input_dict.get("appointment", "") else "2025-05-24",
                "branch_name": input_dict.get("location", "").split(",")[0],
                "branch_address": input_dict.get("location", ""),
                "type": input_dict.get("type", "In-person")
            }
            
            print(f"Notification agent input: {slot_details}")
            result = notification_generator_tool.func(slot_details)
            return {
                "sms_status": "success",
                "email_status": "success",
                "sms_message": result["sms"],
                "email_message": result["email"]
            }
        except Exception as e:
            print(f"Error: Notification generation failed: {str(e)}")
            return {"error": f"Notification generation failed: {str(e)}"}
    
    agent = RunnableLambda(run_notification_generator)
    return agent