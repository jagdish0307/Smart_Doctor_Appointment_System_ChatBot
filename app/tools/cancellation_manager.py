import json
import psycopg2
from dotenv import load_dotenv
import os
import uuid
from datetime import datetime
import re
import logging  # ✅ ADD THIS LINE

load_dotenv()

def get_db_connection():
    return psycopg2.connect(
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD'),
        host=os.getenv('DB_HOST'),
        port=os.getenv('DB_PORT'),
        database=os.getenv('DB_NAME')
    )

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def cancellation_manager_by_slot(input_str):
    """Cancel an appointment using slot_id and update related tables."""
    try:
        # Parse input (JSON string or dict)
        input_dict = json.loads(input_str) if isinstance(input_str, str) else input_str
        slot_id = input_dict.get('slot_id')

        if not slot_id:
            return {"error": "Missing slot_id"}

        with get_db_connection() as conn:
            with conn.cursor() as cur:
                # Retrieve appointment details by slot_id
                cur.execute("""
                    SELECT patient_id, branch_id, patient_name, patient_mobile_number,
                           date, time, symptoms
                    FROM appointments
                    WHERE slot_id = %s
                """, (slot_id,))
                appointment = cur.fetchone()

                if not appointment:
                    return {"error": f"No appointment found for slot_id: {slot_id}"}

                # Unpack appointment details
                patient_id, branch_id, patient_name, patient_mobile_number, date, time, symptoms = appointment

                # Verify the slot exists
                cur.execute("SELECT status FROM slots WHERE slot_id = %s", (slot_id,))
                slot_status = cur.fetchone()
                if not slot_status:
                    return {"error": f"Slot {slot_id} does not exist"}

                # Update slot status to 'Available'
                cur.execute("UPDATE slots SET status = 'Available' WHERE slot_id = %s", (slot_id,))

                # Insert record into cancelled_appointments
                cur.execute("""
                    INSERT INTO cancelled_appointments 
                    (patient_id, branch_id, patient_name, patient_mobile_number, date, time, symptoms)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (patient_id, branch_id, patient_name, patient_mobile_number, date, time, symptoms))

                # Delete appointment from appointments table
                cur.execute("DELETE FROM appointments WHERE slot_id = %s", (slot_id,))

                # Commit the transaction
                conn.commit()

        return {
            "status": "success",
            "message": f"Appointment cancelled for {patient_name} on {date} at {time}",
            "patient_id": patient_id,
            "slot_id": slot_id
        }

    except Exception as e:
        logging.error("Cancellation failed", exc_info=True)
        return {"error": f"Cancellation failed: {str(e)}"}


# from langchain.tools import Tool
# import psycopg2
# from dotenv import load_dotenv
# import os
# import json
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

# def cancellation_manager_by_slot(input_data: Union[str, Dict]) -> Dict:
#     """
#     Cancel an appointment using slot_id and update related tables.
    
#     Args:
#         input_data: JSON string or dict containing 'slot_id'.
    
#     Returns:
#         Dict with 'status', 'message', 'patient_id', 'slot_id' on success,
#         or 'error' on failure.
#     """
#     try:
#         # Parse input
#         input_dict = json.loads(input_data) if isinstance(input_data, str) else input_data
#         slot_id = input_dict.get('slot_id')

#         if not slot_id:
#             logging.warning("Missing slot_id in input")
#             return {"error": "Missing slot_id"}

#         with get_db_connection() as conn:
#             with conn.cursor() as cur:
#                 # Retrieve appointment details
#                 cur.execute("""
#                     SELECT patient_id, branch_id, patient_name, patient_mobile_number,
#                            date, time, symptoms
#                     FROM appointments
#                     WHERE slot_id = %s
#                 """, (slot_id,))
#                 appointment = cur.fetchone()

#                 if not appointment:
#                     logging.warning(f"No appointment found for slot_id: {slot_id}")
#                     return {"error": f"No appointment found for slot_id: {slot_id}"}

#                 # Unpack appointment details
#                 patient_id, branch_id, patient_name, patient_mobile_number, date, time, symptoms = appointment

#                 # Verify slot exists
#                 cur.execute("SELECT status FROM slots WHERE slot_id = %s", (slot_id,))
#                 slot_status = cur.fetchone()
#                 if not slot_status:
#                     logging.warning(f"Slot {slot_id} does not exist")
#                     return {"error": f"Slot {slot_id} does not exist"}

#                 # Update slot status
#                 cur.execute("UPDATE slots SET status = 'Available' WHERE slot_id = %s", (slot_id,))

#                 # Insert into cancelled_appointments
#                 cur.execute("""
#                     INSERT INTO cancelled_appointments 
#                     (patient_id, branch_id, patient_name, patient_mobile_number, date, time, symptoms)
#                     VALUES (%s, %s, %s, %s, %s, %s, %s)
#                 """, (patient_id, branch_id, patient_name, patient_mobile_number, date, time, symptoms))

#                 # Delete from appointments
#                 cur.execute("DELETE FROM appointments WHERE slot_id = %s", (slot_id,))

#                 # Commit transaction
#                 conn.commit()

#                 logging.info(f"Appointment cancelled for slot_id: {slot_id}")
#                 return {
#                     "status": "success",
#                     "message": f"Appointment cancelled for {patient_name} on {date} at {time}",
#                     "patient_id": patient_id,
#                     "slot_id": slot_id
#                 }

#     except Exception as e:
#         logging.error("Cancellation failed", exc_info=True)
#         return {"error": f"Cancellation failed: {str(e)}"}

# # Create LangChain tool
# cancellation_manager_tool = Tool(
#     name="CancellationManager",
#     func=cancellation_manager_by_slot,
#     description="""
#     Cancels a healthcare appointment using a slot ID. Updates the slots table to set status to 'Available',
#     moves appointment details to cancelled_appointments, and deletes the appointment from the appointments table.
#     Input: JSON string or dict with 'slot_id' (e.g., {'slot_id': 'A12345'}).
#     Output: JSON with 'status', 'message', 'patient_id', 'slot_id' on success, or 'error' on failure.
#     """
# )