
# from langchain_core.runnables import RunnableLambda
# from app.tools.slot_matcher import slot_matcher_tool
# import json

# def create_scheduling_agent():
#     def run_slot_matcher(input_str, time_of_day="Any"):
#         try:
#             input_dict = json.loads(input_str) if isinstance(input_str, str) else input_str
#             if not isinstance(input_dict, dict):
#                 print(f"Error: Expected dictionary, got {type(input_dict)}: {input_dict}")
#                 return {"error": "Invalid input: Expected dictionary"}
#             print(f"Scheduling agent input: {input_dict}, Time of Day: {time_of_day}")
#             return slot_matcher_tool.func(input_dict, time_of_day=time_of_day)
#         except json.JSONDecodeError:
#             print(f"Error: Invalid JSON input: {input_str}")
#             return {"error": "Invalid JSON input"}
    
#     agent = RunnableLambda(run_slot_matcher)
#     return agent



from langchain_core.runnables import RunnableLambda
from app.tools.slot_matcher import slot_matcher_tool
import json
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def create_scheduling_agent():
    def run_slot_matcher(input_str, preferred_time=None):
        try:
            # Parse input string to dictionary if necessary
            input_dict = json.loads(input_str) if isinstance(input_str, str) else input_str
            if not isinstance(input_dict, dict):
                logging.error(f"Expected dictionary, got {type(input_dict)}: {input_dict}")
                return {"error": "Invalid input: Expected dictionary"}
            
            # Ensure is_telehealth is explicitly set: default to False (in-person) if None
            if input_dict.get("is_telehealth") is None:
                input_dict["is_telehealth"] = False
                logging.info("No telehealth preference specified; defaulting to in-person")
            
            # Log the input and preferred_time for debugging
            logging.info(f"Scheduling agent input: {input_dict}, Preferred Time: {preferred_time}")
            
            # Call slot_matcher_tool with the validated input and preferred_time
            return slot_matcher_tool.func(input_dict, preferred_time=preferred_time)
        except json.JSONDecodeError as e:
            logging.error(f"Invalid JSON input: {input_str}, Error: {str(e)}")
            return {"error": "Invalid JSON input"}
        except Exception as e:
            logging.error(f"Scheduling agent error: {str(e)}")
            return {"error": f"Scheduling error: {str(e)}"}
    
    agent = RunnableLambda(run_slot_matcher)
    return agent