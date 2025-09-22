import json
import psycopg2
from dotenv import load_dotenv
import os
import uuid
from datetime import datetime
import re

load_dotenv()

def get_db_connection():
    return psycopg2.connect(
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD'),
        host=os.getenv('DB_HOST'),
        port=os.getenv('DB_PORT'),
        database=os.getenv('DB_NAME')
    )

def appointment_manager(input_str):
    try:
        input_dict = json.loads(input_str) if isinstance(input_str, str) else input_str
        slot_id = input_dict.get('slot_id')
        dr_id = input_dict.get('dr_id')
        branch_id = input_dict.get('branch_id')
        patient_name = input_dict.get('patient_name')
        patient_mobile_number = input_dict.get('patient_mobile_number')
        date = input_dict.get('date')
        time = input_dict.get('time')
        symptoms = input_dict.get('symptoms')
        
        if not all([slot_id, dr_id, branch_id, patient_name, patient_mobile_number, date, time]):
            return {"error": "Missing required appointment details"}
        
        # Validate date format
        try:
            datetime.strptime(date, '%Y-%m-%d')
        except ValueError:
            return {"error": f"Invalid date format: {date}. Expected YYYY-MM-DD"}
        
        # Validate time format
        if not re.match(r'^\d{2}:\d{2}$', time):
            return {"error": f"Invalid time format: {time}. Expected HH:MM"}
        
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                # Check slot availability
                cur.execute("SELECT status FROM slots WHERE slot_id = %s", (slot_id,))
                slot_status = cur.fetchone()
                if not slot_status:
                    return {"error": f"Slot {slot_id} does not exist"}
                if slot_status[0] != 'Available':
                    return {"error": f"Slot {slot_id} is not available"}
                
                # Update slot status
                cur.execute("UPDATE slots SET status = 'Booked' WHERE slot_id = %s", (slot_id,))
                
                # Insert into appointments
                patient_id = str(uuid.uuid4())
                cur.execute("""
                    INSERT INTO appointments (patient_id, patient_name, patient_mobile_number, dr_id, branch_id, date, time, symptoms, slot_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (patient_id, patient_name, patient_mobile_number, dr_id, branch_id, date, time, symptoms, slot_id))
                
                conn.commit()
        
        return {
            "status": "success",
            "message": f"Appointment booked for {patient_name} on {date} at {time}",
            "slot_id": slot_id,
            "patient_id": patient_id
        }
    
    except Exception as e:
        return {"error": f"Appointment booking failed: {str(e)}"}



# from langchain.tools import Tool
# import psycopg2
# from dotenv import load_dotenv
# import os
# import json
# import uuid
# from datetime import datetime
# import re
# import logging
# from typing import Union, Dict

# load_dotenv()

# # Configure logging
# logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# def get_db_connection():
#     """Establish a database connection."""
#     try:
#         return psycopg2.connect(
#             user=os.getenv('DB_USER'),
#             password=os.getenv('DB_PASSWORD'),
#             host=os.getenv('DB_HOST'),
#             port=os.getenv('DB_PORT'),
#             database=os.getenv('DB_NAME')
#         )
#     except Exception as e:
#         logging.error(f"Database connection failed: {str(e)}")
#         raise

# def appointment_manager(input_data: Union[str, Dict]) -> Dict:
#     """
#     Book a healthcare appointment and update related tables.
    
#     Args:
#         input_data: JSON string or dict containing slot_id, dr_id, branch_id,
#                    patient_name, patient_mobile_number, date, time, and optional symptoms.
    
#     Returns:
#         Dict with 'status', 'message', 'slot_id', 'patient_id' on success,
#         or 'error' on failure.
#     """
#     try:
#         # Parse input
#         input_dict = json.loads(input_data) if isinstance(input_data, str) else input_data
#         slot_id = input_dict.get('slot_id')
#         dr_id = input_dict.get('dr_id')
#         branch_id = input_dict.get('branch_id')
#         patient_name = input_dict.get('patient_name')
#         patient_mobile_number = input_dict.get('patient_mobile_number')
#         date = input_dict.get('date')
#         time = input_dict.get('time')
#         symptoms = input_dict.get('symptoms', 'unknown')

#         # Validate required fields
#         if not all([slot_id, dr_id, branch_id, patient_name, patient_mobile_number, date, time]):
#             logging.warning("Missing required appointment details")
#             return {"error": "Missing required appointment details"}

#         # Validate date format
#         try:
#             datetime.strptime(date, '%Y-%m-%d')
#         except ValueError:
#             logging.warning(f"Invalid date format: {date}")
#             return {"error": f"Invalid date format: {date}. Expected YYYY-MM-DD"}

#         # Validate time format
#         if not re.match(r'^\d{2}:\d{2}$', time):
#             logging.warning(f"Invalid time format: {time}")
#             return {"error": f"Invalid time format: {time}. Expected HH:MM"}

#         with get_db_connection() as conn:
#             with conn.cursor() as cur:
#                 # Check slot availability
#                 cur.execute("SELECT status FROM slots WHERE slot_id = %s", (slot_id,))
#                 slot_status = cur.fetchone()
#                 if not slot_status:
#                     logging.warning(f"Slot {slot_id} does not exist")
#                     return {"error": f"Slot {slot_id} does not exist"}
#                 if slot_status[0] != 'Available':
#                     logging.warning(f"Slot {slot_id} is not available")
#                     return {"error": f"Slot {slot_id} is not available"}

#                 # Update slot status
#                 cur.execute("UPDATE slots SET status = 'Booked' WHERE slot_id = %s", (slot_id,))

#                 # Insert into appointments
#                 patient_id = str(uuid.uuid4())
#                 cur.execute("""
#                     INSERT INTO appointments 
#                     (patient_id, patient_name, patient_mobile_number, dr_id, branch_id, date, time, symptoms, slot_id)
#                     VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
#                 """, (patient_id, patient_name, patient_mobile_number, dr_id, branch_id, date, time, symptoms, slot_id))

#                 # Commit transaction
#                 conn.commit()

#                 logging.info(f"Appointment booked for slot_id: {slot_id}")
#                 return {
#                     "status": "success",
#                     "message": f"Appointment booked for {patient_name} on {date} at {time}",
#                     "slot_id": slot_id,
#                     "patient_id": patient_id
#                 }

#     except Exception as e:
#         logging.error("Appointment booking failed", exc_info=True)
#         return {"error": f"Appointment booking failed: {str(e)}"}

# # Create LangChain tool
# appointment_manager_tool = Tool(
#     name="AppointmentManager",
#     func=appointment_manager,
#     description="""
#     Books a healthcare appointment by updating the slots table to 'Booked' and inserting details into the appointments table.
#     Input: JSON string or dict with slot_id, dr_id, branch_id, patient_name, patient_mobile_number, date (YYYY-MM-DD), 
#            time (HH:MM), and optional symptoms (e.g., {'slot_id': 'A12345', 'dr_id': 'DR0673', ...}).
#     Output: JSON with 'status', 'message', 'slot_id', 'patient_id' on success, or 'error' on failure.
#     """
# )