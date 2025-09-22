# import sys
# import os
# sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
# import streamlit as st
# import json
# from app.agents.triage_agent import create_triage_agent
# from app.agents.scheduling_agent import create_scheduling_agent
# from app.agents.notification_agent import create_notification_agent
# from app.tools.appointment_manager import appointment_manager
# import psycopg2
# from dotenv import load_dotenv
# from datetime import datetime
# import pandas as pd
# import re

# load_dotenv()

# def get_db_connection():
#     return psycopg2.connect(
#         user=os.getenv('DB_USER'),
#         password=os.getenv('DB_PASSWORD'),
#         host=os.getenv('DB_HOST'),
#         port=os.getenv('DB_PORT'),
#         database=os.getenv('DB_NAME')
#     )

# @st.cache_data(ttl=3600)
# def get_locations():
#     with get_db_connection() as conn:
#         with conn.cursor() as cur:
#             cur.execute('SELECT DISTINCT branch_name FROM branches')
#             locations = [row[0].replace("Shri Hospital - ", "") for row in cur.fetchall()]
#     return ["Any"] + sorted(locations)

# triage_agent = create_triage_agent()
# scheduling_agent = create_scheduling_agent()
# notification_agent = create_notification_agent()

# st.title("Healthcare Appointment System")

# # Initialize session state
# if 'confirmation_status' not in st.session_state:
#     st.session_state.confirmation_status = None
# if 'appointment_result' not in st.session_state:
#     st.session_state.appointment_result = None
# if 'error_message' not in st.session_state:
#     st.session_state.error_message = None
# if 'notification_result' not in st.session_state:
#     st.session_state.notification_result = None
# if 'selected_slot' not in st.session_state:
#     st.session_state.selected_slot = None
# if 'scheduling_result' not in st.session_state:
#     st.session_state.scheduling_result = None
# if 'triage_result' not in st.session_state:
#     st.session_state.triage_result = None

# # Input form
# with st.form(key="appointment_form"):
#     symptoms = st.text_input("Symptoms", placeholder="e.g., severe headache, seizures", value="chest pain")
#     duration = st.text_input("Duration of Symptoms", placeholder="e.g., 2 hours", value="2 hours")
#     history = st.text_input("Medical History", placeholder="e.g., none", value="none")
#     date = st.date_input(
#         "Preferred Date",
#         min_value=datetime.now().date(),
#         value=None,
#         format="DD-MM-YYYY"
#     )
#     time_of_day = st.selectbox("Preferred Time of Day", ["Any", "Morning", "Afternoon", "Evening", "Night"], index=0)
#     telehealth = st.selectbox("Appointment Type", ["Any", "In-person", "Telehealth"], index=0)
#     gender = st.selectbox("Doctor Gender", ["Any", "Male", "Female"], index=0)
#     location = st.selectbox("Location", get_locations(), index=0)
#     insurance = st.selectbox("Insurance", ["Any", "Yes", "No"], index=0)
#     patient_name = st.text_input("Patient Name", placeholder="e.g., Jane Doe", value="appasaheb")
#     patient_mobile = st.text_input("Patient Mobile Number", placeholder="e.g., +919876543210", value="1234567898")
#     submit_button = st.form_submit_button("Submit")

# if submit_button:
#     if not symptoms or not patient_name or not patient_mobile:
#         st.error("Please enter symptoms, patient name, and mobile number.")
#         st.stop()
    
#     triage_input = {
#         "symptoms": symptoms,
#         "duration": duration,
#         "history": history
#     }
#     try:
#         triage_result = triage_agent.invoke(json.dumps(triage_input))
#         st.session_state.triage_result = triage_result
#         print(f"Triage result: {triage_result}")
#     except Exception as e:
#         st.error(f"Triage failed: {str(e)}")
#         print(f"Triage error: {str(e)}")
#         st.stop()
    
#     triage_specialization = triage_result.get("specialization", "Any")
#     scheduling_input = {
#         "specialization": triage_specialization,
#         "date": date.strftime("%d-%m-%Y") if date else None,
#         "is_telehealth": None if telehealth == "Any" else (telehealth == "Telehealth"),
#         "gender": gender,
#         "location": None if location == "Any" else location,
#         "is_insurance": None if insurance == "Any" else (insurance == "Yes"),
#         "urgency": triage_result.get("urgency", "Medium (5/10)")
#     }
#     print(f"Scheduling input: {scheduling_input}")
#     try:
#         scheduling_result = scheduling_agent.invoke(json.dumps(scheduling_input), time_of_day=time_of_day)
#         st.session_state.scheduling_result = scheduling_result
#         print(f"Scheduling result: {scheduling_result}")
#     except Exception as e:
#         st.error(f"Scheduling failed: {str(e)}")
#         print(f"Scheduling error: {str(e)}")
#         st.stop()

# # Display triage and scheduling results
# if st.session_state.triage_result:
#     st.markdown("### Triage Result")
#     urgency = st.session_state.triage_result.get('urgency', 'Medium (5/10)')
#     recommendation = st.session_state.triage_result.get('recommendation', '')
#     rationale = st.session_state.triage_result.get('rationale', '')
#     alert = st.session_state.triage_result.get('alert', '')
#     guidance = st.session_state.triage_result.get('guidance', '')
    
#     st.markdown(f"""
#     - **Urgency**: {urgency} – {alert.split('.')[0] if alert else 'Possible urgency'}.
#     - **Recommendation**: {recommendation}.
#     - **Rationale**: {rationale}.
#     - **Alert**: {alert}
#     - **Patient Guidance**: {guidance}
#     """)
#     st.markdown("")

# if st.session_state.scheduling_result:
#     st.markdown("## Output (Smart Appointment Scheduling)")
#     if isinstance(st.session_state.scheduling_result, dict) and "error" in st.session_state.scheduling_result:
#         st.error(f"Scheduling failed: {st.session_state.scheduling_result['error']}")
#         print(f"Scheduling error: {st.session_state.scheduling_result['error']}")
#         st.stop()
    
#     st.markdown("### Available Slots for Selection")
#     slot_options = []
#     for i, slot in enumerate(st.session_state.scheduling_result):
#         appointment = slot.get('appointment', '')
#         location = slot.get('location', '')
#         time_of_day_label = slot.get('time_of_day', 'Any')
#         label = f"Slot {i+1}: {appointment}, {location} ({time_of_day_label})"
#         slot_options.append((label, slot))
    
#     selected_slot_label = st.radio("Choose a slot:", [opt[0] for opt in slot_options], index=None, key="slot_selection")
#     if selected_slot_label:
#         st.session_state.selected_slot = next((opt[1] for opt in slot_options if opt[0] == selected_slot_label), None)
    
#     if st.session_state.selected_slot:
#         appointment = st.session_state.selected_slot.get('appointment', '')
#         location = st.session_state.selected_slot.get('location', '')
#         appointment_type = st.session_state.selected_slot.get('type', None)
#         instructions = st.session_state.selected_slot.get('instructions', 'Arrive 15 minutes early.')
#         ehr_update = st.session_state.selected_slot.get('ehr_update', '')
        
#         # Verify specialization
#         scheduled_specialization = appointment.split(', ')[1].lower()
#         if scheduled_specialization != st.session_state.triage_result['specialization'].lower():
#             st.error(f"Mismatch: Scheduled for {scheduled_specialization}, expected {st.session_state.triage_result['specialization']}")
#             print(f"Specialization mismatch: scheduled {scheduled_specialization}, expected {st.session_state.triage_result['specialization']}")
#             st.stop()
        
#         # Verify gender
#         doctor_name = appointment.split(', ')[0].replace('Dr. ', '').split(' ')[0]
#         if gender != "Any":
#             with get_db_connection() as conn:
#                 with conn.cursor() as cur:
#                     cur.execute("SELECT gender FROM doctors WHERE \"Name\" ILIKE %s", (f'Dr. {doctor_name}%',))
#                     doctor_gender = cur.fetchone()
#                     if doctor_gender and doctor_gender[0].lower() != gender.lower():
#                         st.error(f"Gender mismatch: doctor {doctor_name} is {doctor_gender[0]}, requested {gender}")
#                         print(f"Gender mismatch: doctor {doctor_name} is {doctor_gender[0]}, requested {gender}")
#                         st.stop()
        
#         st.markdown(f"""
#         ### Selected Slot
#         - **Appointment**: {appointment}, 30-minute consult.
#         - **Location**: {location}.
#         """)
#         if appointment_type:
#             st.markdown(f"- **Type**: {appointment_type}.")
#         st.markdown(f"- **Patient Instructions**: {instructions}.")
#         st.markdown(f"- **EHR Update**: {ehr_update}")
        
#         with st.form(key="confirmation_form"):
#             confirm = st.radio("Confirm this Appointment?", ["Yes", "No"], index=None, key="confirm_appointment")
#             confirm_button = st.form_submit_button("Confirm")
        
#         if confirm_button and confirm:
#             st.session_state.confirmation_status = confirm
#             st.session_state.error_message = None
#             if confirm == "Yes":
#                 date_str = appointment.split(' on ')[1]
#                 time_str = appointment.split(', ')[2].split(' on ')[0]
#                 try:
#                     if re.match(r'^\d{2}:\d{2}$', time_str):
#                         time_formatted = time_str
#                     else:
#                         time_obj = pd.to_datetime(time_str, format='%I:%M %p').time()
#                         time_formatted = time_obj.strftime('%H:%M')
#                 except ValueError as e:
#                     st.error(f"Invalid time format: {time_str}")
#                     print(f"Time parsing error: {str(e)}")
#                     st.stop()
                
#                 appointment_details = {
#                     "slot_id": st.session_state.selected_slot.get("slot_id"),
#                     "dr_id": st.session_state.selected_slot.get("dr_id"),
#                     "branch_id": st.session_state.selected_slot.get("branch_id"),
#                     "patient_name": patient_name,
#                     "patient_mobile_number": patient_mobile,
#                     "date": date_str,
#                     "time": time_formatted,
#                     "symptoms": symptoms
#                 }
#                 print(f"Appointment details: {appointment_details}")
#                 try:
#                     appointment_result = appointment_manager(json.dumps(appointment_details))
#                     print(f"Appointment result: {appointment_result}")
#                     st.session_state.appointment_result = appointment_result
#                     if "error" in appointment_result:
#                         st.session_state.error_message = appointment_result['error']
#                         st.error(st.session_state.error_message)
#                         print(f"Appointment error: {appointment_result['error']}")
#                         st.stop()
#                     else:
#                         notification_result = notification_agent.invoke(json.dumps(st.session_state.selected_slot))
#                         st.session_state.notification_result = notification_result
#                         print(f"Notification result: {notification_result}")
#                 except Exception as e:
#                     st.session_state.error_message = f"Appointment booking failed: {str(e)}"
#                     st.error(st.session_state.error_message)
#                     print(f"Appointment booking error: {str(e)}")
#                     st.stop()
            
#             if confirm == "Yes":
#                 st.markdown("### Booking Confirmation")
#                 st.markdown(f"Dear {patient_name}, your booking is confirmed!")
#                 st.markdown(f"- **Appointment**: {appointment}, 30-minute consult.")
#                 st.markdown(f"- **Location**: {location}")
#                 if appointment_type:
#                     st.markdown(f"- **Type**: {appointment_type}.")
#                 st.markdown(f"- **Patient Instructions**: {instructions}")
#                 st.markdown(f"- **Booking Status**: Slot {appointment_details['slot_id']} updated to 'Booked'.")
#                 if st.session_state.notification_result:
#                     st.markdown("### Notification Sent")
#                     sms_message = st.session_state.notification_result.get('sms_message', 'Notification sent.')
#                     email_message = st.session_state.notification_result.get('email_message', 'Notification sent.')
#                     st.markdown(f"- **SMS**: {sms_message}")
#                     st.markdown(f"- **Email**:\n{email_message}")
#             elif confirm == "No":
#                 st.markdown("### Booking Status")
#                 st.markdown("- **Cancelled**: Booking cancelled.")
#                 st.session_state.appointment_result = None
#                 st.session_state.notification_result = None
#                 st.session_state.selected_slot = None
#                 st.session_state.scheduling_result = None
#                 st.session_state.triage_result = None
#                 st.session_state.confirmation_status = None











# import sys
# import os
# sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# import json
# from datetime import datetime, timedelta
# import pandas as pd
# import re
# import psycopg2
# from dotenv import load_dotenv
# from app.agents.triage_agent import create_triage_agent
# from app.agents.scheduling_agent import create_scheduling_agent
# from app.agents.notification_agent import create_notification_agent
# from app.tools.appointment_manager import appointment_manager
# from app.tools.cancellation_manager import cancellation_manager_by_slot
# from app.config.llm_config import llm  # Groq LLM
# import logging

# load_dotenv()

# # Configure logging
# logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# class HealthcareChatbot:
#     def __init__(self):
#         self.triage_agent = create_triage_agent()
#         self.scheduling_agent = create_scheduling_agent()
#         self.notification_agent = create_notification_agent()
        
#         self.conversation_state = {
#             'step': 'greeting',
#             'patient_data': {},
#             'triage_result': None,
#             'scheduling_result': None,
#             'selected_slot': None,
#             'appointment_result': None,
#             'notification_result': None,
#             'error_count': {}  # Track errors per step for skip detection
#         }
        
#         self.time_options = ["any"]  # Only allow 'any' or specific time
#         self.appointment_types = ["Any", "In-person", "Telehealth"]
#         self.gender_options = ["Any", "Male", "Female"]
#         self.insurance_options = ["Any", "Yes", "No"]
#         self.max_errors = 3  # Max errors before offering skip

#     def get_db_connection(self):
#         try:
#             return psycopg2.connect(
#                 user=os.getenv('DB_USER'),
#                 password=os.getenv('DB_PASSWORD'),
#                 host=os.getenv('DB_HOST'),
#                 port=os.getenv('DB_PORT'),
#                 database=os.getenv('DB_NAME')
#             )
#         except Exception as e:
#             logging.error(f"Database connection error: {str(e)}")
#             return None

#     def get_locations(self):
#         conn = self.get_db_connection()
#         if not conn:
#             return ["Any"]
#         try:
#             with conn.cursor() as cur:
#                 cur.execute('SELECT DISTINCT branch_name FROM branches')
#                 locations = [row[0].replace("Shri Hospital - ", "") for row in cur.fetchall()]
#             return ["Any"] + sorted(locations)
#         except Exception as e:
#             logging.error(f"Error fetching locations: {str(e)}")
#             return ["Any"]
#         finally:
#             conn.close()

#     def correct_symptoms(self, text):
#         """Correct and validate symptoms using Groq LLM."""
#         try:
#             prompt = f"Correct any typos in the following symptom description and return the corrected text. If the input is not a valid medical symptom, return 'Invalid symptoms': {text}"
#             response = llm.invoke(prompt)
#             corrected = response.content.strip()
#             return corrected if corrected != "Invalid symptoms" else None
#         except Exception as e:
#             logging.error(f"Symptom correction error: {str(e)}")
#             return None

#     def validate_date(self, date_str):
#         """Validate date in DD-MM-YYYY format and ensure it's not in the past."""
#         try:
#             date_obj = datetime.strptime(date_str, "%d-%m-%Y")
#             if date_obj.date() < datetime.now().date():
#                 return False
#             return date_obj.strftime("%Y-%m-%d")  # Convert to YYYY-MM-DD for slot_matcher
#         except ValueError:
#             return False

#     def validate_time(self, time_str):
#         """Validate time in HH:MM format."""
#         if time_str.lower() == 'any':
#             return True
#         try:
#             datetime.strptime(time_str, '%H:%M')
#             return True
#         except ValueError:
#             return False

#     def suggest_date(self, urgency):
#         """Suggest a date based on urgency."""
#         today = datetime.now()
#         if "High" in urgency:
#             return today.strftime("%d-%m-%Y")
#         elif "Moderate" in urgency:
#             return (today + timedelta(days=1)).strftime("%d-%m-%Y")
#         else:
#             return (today + timedelta(days=3)).strftime("%d-%m-%Y")

#     def validate_mobile(self, mobile):
#         """Validate 10-digit mobile number."""
#         return bool(re.match(r'^\d{10}$', mobile))

#     def validate_name(self, name):
#         """Validate name (at least two words, alphabetic)."""
#         return bool(re.match(r'^[A-Za-z\s]{2,}\s+[A-Za-z\s]{2,}$', name))

#     def validate_duration(self, duration):
#         """Validate duration format (e.g., '2 hours', '3 days', 'none')."""
#         if duration.lower() in ['none', 'unknown']:
#             return True
#         return bool(re.match(r'^\d+\s*(hours?|hrs?|minutes?|mins?|days?|weeks?)$', duration, re.IGNORECASE))

#     def check_for_skip(self, step):
#         """Check if user is stuck and offer skip option."""
#         self.conversation_state['error_count'][step] = self.conversation_state['error_count'].get(step, 0) + 1
#         if self.conversation_state['error_count'][step] >= self.max_errors:
#             return "You're having trouble with this step. Type 'skip' to start over or try again."
#         return None

#     def process_message(self, user_input):
#         user_input = user_input.strip()
#         user_input_lower = user_input.lower()

#         if user_input_lower == 'skip':
#             self.reset_conversation()
#             return """Conversation reset. How can I assist you today?
# 1. Booking a new appointment
# 2. Canceling an existing appointment"""

#         if any(word in user_input_lower for word in ['cancel', 'cancellation', 'cancel appointment']):
#             return self.handle_cancellation_request()

#         try:
#             if self.conversation_state['step'] == 'greeting':
#                 return self.handle_greeting(user_input_lower)

#             elif self.conversation_state['step'] == 'collect_symptoms':
#                 return self.handle_symptoms(user_input)

#             elif self.conversation_state['step'] == 'collect_duration':
#                 return self.handle_duration(user_input)

#             elif self.conversation_state['step'] == 'collect_history':
#                 return self.handle_medical_history(user_input)

#             elif self.conversation_state['step'] == 'collect_patient_info':
#                 return self.handle_patient_info(user_input)

#             elif self.conversation_state['step'] == 'collect_preferences':
#                 return self.handle_preferences(user_input)

#             elif self.conversation_state['step'] == 'slot_selection':
#                 return self.handle_slot_selection(user_input)

#             elif self.conversation_state['step'] == 'confirmation':
#                 return self.handle_confirmation(user_input_lower)

#             else:
#                 return "I'm not sure how to help with that. Would you like to book a new appointment or cancel an existing one?"
#         except Exception as e:
#             logging.error(f"Error in process_message: {str(e)}")
#             return f"An error occurred: {str(e)}. Type 'skip' to start over or try again."

#     def handle_greeting(self, user_input):
#         if any(word in user_input for word in ['book', 'appointment', 'doctor', 'schedule', 'help', 'hi', 'hello']):
#             self.conversation_state['step'] = 'collect_symptoms'
#             return """Hello! I'm your healthcare appointment assistant. I'll help you book an appointment with the right doctor.

# Please describe your symptoms (e.g., chest pain, headache, fever):"""
#         return """Hello! I can help you with:
# 1. Booking a new appointment
# 2. Canceling an existing appointment

# How can I assist you today?"""

#     def handle_symptoms(self, user_input):
#         if not user_input.strip():
#             skip_message = self.check_for_skip('collect_symptoms')
#             return skip_message or "Please describe your symptoms (e.g., chest pain, headache, fever)."

#         corrected_symptoms = self.correct_symptoms(user_input)
#         if not corrected_symptoms:
#             skip_message = self.check_for_skip('collect_symptoms')
#             return skip_message or "Please provide valid symptoms (e.g., chest pain, headache, fever). Try again."

#         self.conversation_state['patient_data']['symptoms'] = corrected_symptoms
#         self.conversation_state['step'] = 'collect_duration'
#         self.conversation_state['error_count']['collect_symptoms'] = 0
#         return "How long have you been experiencing these symptoms? (e.g., '2 hours', '3 days', 'none')"

#     def handle_duration(self, user_input):
#         if not user_input.strip():
#             skip_message = self.check_for_skip('collect_duration')
#             return skip_message or "Please specify how long you've had these symptoms (e.g., '2 hours', '3 days', 'none')."

#         if not self.validate_duration(user_input):
#             skip_message = self.check_for_skip('collect_duration')
#             return skip_message or "Please provide a valid duration (e.g., '2 hours', '3 days', 'none')."

#         duration = user_input.lower() if user_input.lower() in ['none', 'unknown'] else user_input
#         self.conversation_state['patient_data']['duration'] = duration
#         self.conversation_state['step'] = 'collect_history'
#         self.conversation_state['error_count']['collect_duration'] = 0
#         return "Do you have any relevant medical history? (e.g., 'diabetes', 'none')"

#     def handle_medical_history(self, user_input):
#         if not user_input.strip():
#             skip_message = self.check_for_skip('collect_history')
#             return skip_message or "Please provide your medical history or type 'none'."

#         self.conversation_state['patient_data']['history'] = user_input.lower() if user_input.lower() == 'none' else user_input
#         self.conversation_state['step'] = 'collect_patient_info'
#         self.conversation_state['error_count']['collect_history'] = 0
#         return "Please provide your full name (e.g., 'John Doe'):"

#     def handle_patient_info(self, user_input):
#         if 'name' not in self.conversation_state['patient_data']:
#             if not user_input.strip():
#                 skip_message = self.check_for_skip('collect_patient_info_name')
#                 return skip_message or "Please provide your full name (e.g., 'John Doe')."
#             if not self.validate_name(user_input):
#                 skip_message = self.check_for_skip('collect_patient_info_name')
#                 return skip_message or "Please provide a valid full name (e.g., 'John Doe')."

#             self.conversation_state['patient_data']['name'] = user_input
#             self.conversation_state['error_count']['collect_patient_info_name'] = 0
#             return "Please provide your 10-digit mobile number (e.g., '1234567890'):"

#         elif 'mobile' not in self.conversation_state['patient_data']:
#             if not user_input.strip():
#                 skip_message = self.check_for_skip('collect_patient_info_mobile')
#                 return skip_message or "Please provide your 10-digit mobile number (e.g., '1234567890')."
#             if not self.validate_mobile(user_input):
#                 skip_message = self.check_for_skip('collect_patient_info_mobile')
#                 return skip_message or "Please provide a valid 10-digit mobile number (e.g., '1234567890')."

#             self.conversation_state['patient_data']['mobile'] = user_input
#             self.conversation_state['error_count']['collect_patient_info_mobile'] = 0
#             triage_result = self.run_triage()
#             if triage_result:
#                 self.conversation_state['step'] = 'collect_preferences'
#                 suggested_date = self.suggest_date(triage_result.get('urgency', 'Medium (5/10)'))
#                 return f"""Based on your symptoms:

# **Urgency**: {triage_result.get('urgency', 'Medium (5/10)')}
# **Recommendation**: {triage_result.get('recommendation', '')}
# **Specialization**: {triage_result.get('specialization', 'General Medicine')}
# **Alert**: {triage_result.get('alert', '')}

# Please provide your preferences (comma-separated):
# 1. Date (DD-MM-YYYY, e.g., '{suggested_date}', or 'any')
# 2. Time (HH:MM, e.g., '14:30', or 'any')
# 3. Doctor gender ({'/'.join(self.gender_options)})
# 4. Location ({'/'.join(self.get_locations())})
# 5. Appointment type ({'/'.join(self.appointment_types)})
# 6. Insurance ({'/'.join(self.insurance_options)})

# Example: {suggested_date}, 14:30, Female, Mumbai, In-person, Yes
# Or type 'any' for default options."""
#             skip_message = self.check_for_skip('collect_patient_info_mobile')
#             return skip_message or "Sorry, I couldn't analyze your symptoms. Try again or type 'skip' to start over."

#     def run_triage(self):
#         try:
#             triage_input = {
#                 "symptoms": self.conversation_state['patient_data']['symptoms'],
#                 "duration": self.conversation_state['patient_data']['duration'],
#                 "history": self.conversation_state['patient_data']['history']
#             }
#             triage_result = self.triage_agent.invoke(json.dumps(triage_input))
#             self.conversation_state['triage_result'] = triage_result
#             return triage_result
#         except Exception as e:
#             logging.error(f"Triage error: {str(e)}")
#             return None

#     def handle_preferences(self, user_input):
#         if user_input.lower() == 'any':
#             preferences = ['any'] * 6
#         else:
#             preferences = [pref.strip() for pref in user_input.split(',')]
#             preferences += ['any'] * (6 - len(preferences))  # Pad with 'any'

#         date_pref = None
#         time_pref = None
#         gender_pref = "Any"
#         location_pref = "Any"
#         type_pref = "Any"
#         insurance_pref = "Any"

#         if preferences[0].lower() != 'any':
#             validated_date = self.validate_date(preferences[0])
#             if not validated_date:
#                 skip_message = self.check_for_skip('collect_preferences')
#                 return skip_message or f"Invalid date format. Please use DD-MM-YYYY (e.g., '{self.suggest_date(self.conversation_state['triage_result'].get('urgency', ''))}') or 'any'."
#             date_pref = validated_date

#         if preferences[1].lower() != 'any':
#             if not self.validate_time(preferences[1]):
#                 skip_message = self.check_for_skip('collect_preferences')
#                 return skip_message or f"Invalid time format. Please use HH:MM (e.g., '14:30') or 'any'."
#             time_pref = preferences[1]

#         if preferences[2].lower() != 'any':
#             if preferences[2].title() not in self.gender_options:
#                 skip_message = self.check_for_skip('collect_preferences')
#                 return skip_message or f"Invalid gender. Choose from {', '.join(self.gender_options)}."
#             gender_pref = preferences[2].title()

#         if preferences[3].lower() != 'any':
#             locations = self.get_locations()
#             if preferences[3].title() not in locations:
#                 skip_message = self.check_for_skip('collect_preferences')
#                 return skip_message or f"Invalid location. Choose from {', '.join(locations)}."
#             location_pref = preferences[3].title()

#         if preferences[4].lower() != 'any':
#             if preferences[4].title() not in self.appointment_types:
#                 skip_message = self.check_for_skip('collect_preferences')
#                 return skip_message or f"Invalid appointment type. Choose from {', '.join(self.appointment_types)}."
#             type_pref = preferences[4].title()

#         if preferences[5].lower() != 'any':
#             if preferences[5].title() not in self.insurance_options:
#                 skip_message = self.check_for_skip('collect_preferences')
#                 return skip_message or f"Invalid insurance option. Choose from {', '.join(self.insurance_options)}."
#             insurance_pref = preferences[5].title()

#         self.conversation_state['patient_data'].update({
#             'date': date_pref,
#             'preferred_time': time_pref,
#             'gender': gender_pref,
#             'location': location_pref,
#             'appointment_type': type_pref,
#             'insurance': insurance_pref
#         })

#         scheduling_result = self.run_scheduling()
#         if scheduling_result:
#             self.conversation_state['step'] = 'slot_selection'
#             self.conversation_state['error_count']['collect_preferences'] = 0
#             return self.format_available_slots(scheduling_result)
#         skip_message = self.check_for_skip('collect_preferences')
#         return skip_message or "No slots found. Try different preferences or type 'any'."

#     def run_scheduling(self):
#         try:
#             triage_result = self.conversation_state['triage_result']
#             patient_data = self.conversation_state['patient_data']
            
#             scheduling_input = {
#                 "specialization": triage_result.get("specialization", "Any"),
#                 "date": patient_data.get('date'),
#                 "is_telehealth": None if patient_data.get('appointment_type') == "Any" else (patient_data.get('appointment_type') == "Telehealth"),
#                 "gender": patient_data.get('gender', 'Any'),
#                 "location": None if patient_data.get('location') == "Any" else patient_data.get('location'),
#                 "is_insurance": None if patient_data.get('insurance') == "Any" else (patient_data.get('insurance') == "Yes"),
#                 "urgency": triage_result.get("urgency", "Medium (5/10)")
#             }
#             scheduling_result = self.scheduling_agent.invoke(
#                 json.dumps(scheduling_input), 
#                 preferred_time=patient_data.get('preferred_time', None)
#             )
#             self.conversation_state['scheduling_result'] = scheduling_result
#             return scheduling_result
#         except Exception as e:
#             logging.error(f"Scheduling error: {str(e)}")
#             return None

#     def format_available_slots(self, slots):
#         if not slots or isinstance(slots, dict) and "error" in slots:
#             return "No available slots found. Try different preferences or type 'any'."
        
#         response = "Available appointment slots:\n\n"
#         for i, slot in enumerate(slots, 1):
#             appointment = slot.get('appointment', '')
#             location = slot.get('location', '')
#             appointment_type = slot.get('type', '')
#             time = slot.get('time', 'Not specified')
#             slot_id = slot.get('slot_id')
            
#             response += f"**Option {i} (Slot ID: {slot_id})**:\n"
#             response += f"- {appointment}\n"
#             response += f"- Location: {location}\n"
#             if appointment_type:
#                 response += f"- Type: {appointment_type}\n"
#             response += f"- Time: {time}\n\n"
        
#         response += "Please type the option number (e.g., '1') to select a slot:"
#         return response

#     def handle_slot_selection(self, user_input):
#         try:
#             slot_number = int(user_input.strip()) - 1
#             scheduling_result = self.conversation_state['scheduling_result']
            
#             if 0 <= slot_number < len(scheduling_result):
#                 selected_slot = scheduling_result[slot_number]
#                 self.conversation_state['selected_slot'] = selected_slot
#                 self.conversation_state['step'] = 'confirmation'
#                 self.conversation_state['error_count']['slot_selection'] = 0
                
#                 appointment = selected_slot.get('appointment', '')
#                 location = selected_slot.get('location', '')
#                 appointment_type = selected_slot.get('type', '')
#                 instructions = selected_slot.get('instructions', 'Arrive 15 minutes early.')
                
#                 return f"""You've selected:

# **Appointment**: {appointment} (30-minute consultation)
# **Location**: {location}
# **Type**: {appointment_type or 'Not specified'}
# **Instructions**: {instructions}

# Type 'yes' to confirm or 'no' to cancel."""
#             skip_message = self.check_for_skip('slot_selection')
#             return skip_message or "Please select a valid option number."
#         except ValueError:
#             skip_message = self.check_for_skip('slot_selection')
#             return skip_message or "Please enter a number (e.g., '1')."

#     def handle_confirmation(self, user_input):
#         if user_input in ['yes', 'y', 'confirm', 'ok']:
#             return self.confirm_appointment()
#         elif user_input in ['no', 'n', 'cancel']:
#             self.reset_conversation()
#             return "Booking cancelled. Can I help you with anything else?"
#         skip_message = self.check_for_skip('confirmation')
#         return skip_message or "Please type 'yes' to confirm or 'no' to cancel."

#     def confirm_appointment(self):
#         try:
#             selected_slot = self.conversation_state['selected_slot']
#             patient_data = self.conversation_state['patient_data']
#             appointment = selected_slot.get('appointment', '')
#             date_str = appointment.split(' on ')[1]
#             time_str = appointment.split(', ')[2].split(' on ')[0]
            
#             try:
#                 if re.match(r'^\d{2}:\d{2}$', time_str):
#                     time_formatted = time_str
#                 else:
#                     time_obj = pd.to_datetime(time_str, format='%I:%M %p').time()
#                     time_formatted = time_obj.strftime('%H:%M')
#             except ValueError:
#                 time_formatted = time_str
            
#             appointment_details = {
#                 "slot_id": selected_slot.get("slot_id"),
#                 "dr_id": selected_slot.get("dr_id"),
#                 "branch_id": selected_slot.get("branch_id"),
#                 "patient_name": patient_data['name'],
#                 "patient_mobile_number": patient_data['mobile'],
#                 "date": date_str,
#                 "time": time_formatted,
#                 "symptoms": patient_data['symptoms']
#             }
#             appointment_result = appointment_manager(json.dumps(appointment_details))
#             if "error" in appointment_result:
#                 return f"Booking error: {appointment_result['error']}"
            
#             try:
#                 notification_result = self.notification_agent.invoke(json.dumps(selected_slot))
#                 self.conversation_state['notification_result'] = notification_result
#             except Exception as e:
#                 logging.error(f"Notification error: {str(e)}")
            
#             location = selected_slot.get('location', '')
#             appointment_type = selected_slot.get('type', '')
#             instructions = selected_slot.get('instructions', 'Arrive 15 minutes early.')
#             if selected_slot.get('insurance', 'False').lower() == 'true':
#                 instructions += " Please bring your insurance card."

#             response = f"""🎉 Appointment Confirmed!

# Dear {patient_data['name']}, your appointment is booked:

# - Appointment: {appointment} (30-minute consultation)
# - Location: {location}
# - Type: {appointment_type or 'Not specified'}
# - Instructions: {instructions}
# - Booking Status: Slot {appointment_details['slot_id']} updated to 'Booked'

# Notifications:
# - SMS: {notification_result.get('sms_message', 'Sent')}
# - Email: {notification_result.get('email_message', 'Sent')}

# Can I help you with anything else?"""
            
#             self.reset_conversation()
#             return response
#         except Exception as e:
#             logging.error(f"Error confirming appointment: {str(e)}")
#             return f"Error confirming appointment: {str(e)}. Type 'skip' to start over."

#     def handle_cancellation_request(self):
#         self.conversation_state['step'] = 'cancellation'
#         return "Please enter your appointment slot ID to cancel (e.g., 'A12345'):"

#     def handle_cancellation(self, user_input):
#         try:
#             slot_id = user_input.strip()
#             if not slot_id:
#                 skip_message = self.check_for_skip('cancellation')
#                 return skip_message or "Please provide a valid slot ID (e.g., 'A12345')."
            
#             cancellation_details = {"slot_id": slot_id}
#             cancellation_result = cancellation_manager_by_slot(json.dumps(cancellation_details))
#             if "error" in cancellation_result:
#                 skip_message = self.check_for_skip('cancellation')
#                 return skip_message or f"Cancellation error: {cancellation_result['error']}"
            
#             response = f"""✅ Appointment Cancelled!

# {cancellation_result.get('message', 'Your appointment has been cancelled.')}

# Can I help you with anything else?"""
#             self.reset_conversation()
#             return response
#         except Exception as e:
#             logging.error(f"Error cancelling appointment: {str(e)}")
#             skip_message = self.check_for_skip('cancellation')
#             return skip_message or f"Error cancelling appointment: {str(e)}"

#     def reset_conversation(self):
#         self.conversation_state = {
#             'step': 'greeting',
#             'patient_data': {},
#             'triage_result': None,
#             'scheduling_result': None,
#             'selected_slot': None,
#             'appointment_result': None,
#             'notification_result': None,
#             'error_count': {}
#         }

# def main():
#     chatbot = HealthcareChatbot()
#     print("=" * 60)
#     print("🏥 HEALTHCARE APPOINTMENT CHATBOT")
#     print("=" * 60)
#     print("Welcome! I can help you book or cancel appointments.")
#     print("Type 'quit' or 'exit' to end the conversation.")
#     print("=" * 60)
#     print("\nBot: Hello! I can help you with:")
#     print("1. Booking a new appointment")
#     print("2. Canceling an existing appointment")
#     print("\nHow can I assist you today?")
    
#     while True:
#         try:
#             user_input = input("\nYou: ").strip()
#             if user_input.lower() in ['quit', 'exit', 'bye']:
#                 print("\nBot: Thank you for using our system. Take care!")
#                 break
#             if not user_input:
#                 print("Bot: Please type something or 'quit' to exit.")
#                 continue
#             if chatbot.conversation_state['step'] == 'cancellation':
#                 response = chatbot.handle_cancellation(user_input)
#             else:
#                 response = chatbot.process_message(user_input)
#             print(f"\nBot: {response}")
#         except KeyboardInterrupt:
#             print("\n\nBot: Thank you for using our system. Take care!")
#             break
#         except Exception as e:
#             logging.error(f"Main loop error: {str(e)}")
#             print(f"\nBot: Error: {str(e)}. Type 'skip' to start over or 'quit' to exit.")

# if __name__ == "__main__":
#     main()














# import sys
# import os
# sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# import json
# from datetime import datetime, timedelta
# import pandas as pd
# import re
# import psycopg2
# from dotenv import load_dotenv
# from app.agents.triage_agent import create_triage_agent
# from app.agents.scheduling_agent import create_scheduling_agent
# from app.agents.notification_agent import create_notification_agent
# from app.tools.appointment_manager import appointment_manager
# from app.tools.cancellation_manager import cancellation_manager_by_slot
# from app.config.llm_config import llm
# import logging
# import streamlit as st
# from langchain.prompts import ChatPromptTemplate
# from langchain.memory import ConversationBufferMemory
# from langchain.schema import HumanMessage, SystemMessage, AIMessage
# from fuzzywuzzy import fuzz
# import uuid

# load_dotenv()

# # Configure logging
# logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# class HealthcareChatbot:
#     def __init__(self):
#         self.triage_agent = create_triage_agent()
#         self.scheduling_agent = create_scheduling_agent()
#         self.notification_agent = create_notification_agent()
#         self.time_options = ["any"]
#         self.appointment_types = ["Any", "In-person", "Telehealth"]
#         self.gender_options = ["Any", "Male", "Female"]
#         self.insurance_options = ["Any", "Yes", "No"]
#         self.max_errors = 3

#         # LangChain setup
#         self.memory = ConversationBufferMemory(return_messages=True)
#         self.prompt_template = ChatPromptTemplate.from_messages([
#             SystemMessage(content="""You are HealthConnect, an intelligent and empathetic AI for doctor appointment scheduling. Follow these instructions precisely:
#             - Use a professional, warm tone with emojis (😊, 🌟, ⚠️) for engagement.
#             - Personalize responses with the user's name (e.g., 'Dear Kapil').
#             - Accurately classify user intent (book, cancel, name, symptoms) even with misspellings (e.g., 'cancle' → cancel).
#             - For booking: Collect symptoms, duration, history, name, mobile, then triage and schedule.
#             - For cancellation: Prompt for slot ID and process immediately.
#             - Provide structured outputs for triage (urgency, recommendation, rationale, guidance, alert) and booking (appointment, location, type, instructions, slot ID).
#             - After confirmation, clear chat history and reset state.
#             - Handle errors gracefully with 'Click Skip to start over' messages.
#             - Use conversation history, user data, and agent results to craft context-aware responses.
#             - Avoid medical advice beyond triage guidance."""),
#             ("human", "{history}"),
#             ("human", "Current input: {input}\nUser data: {user_data}\nTriage result: {triage_result}\nScheduling result: {scheduling_result}")
#         ])

#     def get_db_connection(self):
#         try:
#             return psycopg2.connect(
#                 user=os.getenv('DB_USER'),
#                 password=os.getenv('DB_PASSWORD'),
#                 host=os.getenv('DB_HOST'),
#                 port=os.getenv('DB_PORT'),
#                 database=os.getenv('DB_NAME')
#             )
#         except Exception as e:
#             logging.error(f"Database connection error: {str(e)}")
#             return None

#     def check_slot_status(self, slot_id):
#         conn = self.get_db_connection()
#         if not conn:
#             logging.error("Failed to connect to database for slot status check")
#             return False
#         try:
#             with conn.cursor() as cur:
#                 cur.execute("SELECT status FROM slots WHERE slot_id = %s", (slot_id,))
#                 result = cur.fetchone()
#                 if result and result[0] == 'Available':
#                     return True
#                 logging.warning(f"Slot {slot_id} is not available or does not exist")
#                 return False
#         except Exception as e:
#             logging.error(f"Error checking slot status: {str(e)}")
#             return False
#         finally:
#             conn.close()

#     def insert_appointment(self, appointment_details):
#         conn = self.get_db_connection()
#         if not conn:
#             logging.error("Failed to connect to database for appointment insertion")
#             return False
#         try:
#             # Validate required fields
#             patient_id = appointment_details.get('patient_id')
#             dr_id = appointment_details.get('dr_id')
#             branch_id = appointment_details.get('branch_id')
#             patient_name = appointment_details.get('patient_name')
#             patient_mobile = appointment_details.get('patient_mobile_number')
#             date = appointment_details.get('date')
#             time = appointment_details.get('time')
#             symptoms = appointment_details.get('symptoms')
#             slot_id = appointment_details.get('slot_id')
#             if not all([patient_id, dr_id, branch_id, patient_name, patient_mobile, date, time, symptoms, slot_id]):
#                 logging.error(f"Missing required appointment fields: {appointment_details}")
#                 return False
#             with conn.cursor() as cur:
#                 cur.execute(
#                     """
#                     INSERT INTO appointments (patient_id, dr_id, branch_id, patient_name, patient_mobile_number, date, time, symptoms, slot_id)
#                     VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
#                     """,
#                     (patient_id, dr_id, branch_id, patient_name, patient_mobile, date, time, symptoms, slot_id)
#                 )
#                 conn.commit()
#             logging.info(f"Appointment inserted for {patient_name}, slot {slot_id}")
#             return True
#         except Exception as e:
#             logging.error(f"Error inserting appointment: {str(e)}")
#             return False
#         finally:
#             conn.close()

#     def insert_cancellation(self, slot_id, appointment_details):
#         conn = self.get_db_connection()
#         if not conn:
#             logging.error("Failed to connect to database for cancellation insertion")
#             return False
#         try:
#             # Generate a new patient_id for the cancellation record
#             patient_id = str(uuid.uuid4())
#             # Extract details from appointment
#             patient_name = appointment_details.get('patient_name', 'Unknown')
#             patient_mobile = appointment_details.get('patient_mobile_number', 'Unknown')
#             branch_id = appointment_details.get('branch_id')
#             date = appointment_details.get('date')
#             time = appointment_details.get('time')
#             symptoms = appointment_details.get('symptoms')
#             cancellation_time = datetime.now()
#             with conn.cursor() as cur:
#                 cur.execute(
#                     """
#                     INSERT INTO cancelled_appointments (patient_id, branch_id, patient_name, patient_mobile_number, date, time, symptoms, cancellation_time)
#                     VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
#                     """,
#                     (patient_id, branch_id, patient_name, patient_mobile, date, time, symptoms, cancellation_time)
#                 )
#                 conn.commit()
#             logging.info(f"Cancellation recorded for {patient_name}, slot {slot_id}")
#             return True
#         except Exception as e:
#             logging.error(f"Error inserting cancellation: {str(e)}")
#             return False
#         finally:
#             conn.close()

#     def get_locations(self):
#         conn = self.get_db_connection()
#         if not conn:
#             return ["Any"]
#         try:
#             with conn.cursor() as cur:
#                 cur.execute('SELECT DISTINCT branch_name FROM branches')
#                 locations = [row[0].replace("Shri Hospital - ", "") for row in cur.fetchall()]
#             return ["Any"] + sorted(locations)
#         except Exception as e:
#             logging.error(f"Error fetching locations: {str(e)}")
#             return ["Any"]
#         finally:
#             conn.close()

#     def correct_symptoms(self, text):
#         try:
#             prompt = f"Correct typos in the symptom description and return the corrected text. If not a valid medical symptom, return 'Invalid symptoms': {text}"
#             response = llm.invoke(prompt)
#             corrected = response.content.strip()
#             return corrected if corrected != "Invalid symptoms" else None
#         except Exception as e:
#             logging.error(f"Symptom correction error: {str(e)}")
#             return None

#     def validate_date(self, date_str):
#         try:
#             date_obj = datetime.strptime(date_str, "%d-%m-%Y")
#             if date_obj.date() < datetime.now().date():
#                 return False
#             return date_obj.strftime("%Y-%m-%d")
#         except ValueError:
#             return False

#     def validate_time(self, time_str):
#         if time_str.lower() == 'any':
#             return True
#         try:
#             datetime.strptime(time_str, '%H:%M')
#             return True
#         except ValueError:
#             return False

#     def suggest_date(self, urgency):
#         today = datetime.now()
#         if "High" in urgency:
#             return today.strftime("%d-%m-%Y")
#         elif "Moderate" in urgency:
#             return (today + timedelta(days=1)).strftime("%d-%m-%Y")
#         else:
#             return (today + timedelta(days=3)).strftime("%d-%m-%Y")

#     def validate_mobile(self, mobile):
#         return bool(re.match(r'^\d{10}$', mobile))

#     def validate_name(self, name):
#         return bool(re.match(r'^[A-Za-z\s]{2,}\s+[A-Za-z\s]{2,}$', name))

#     def validate_duration(self, duration):
#         if duration.lower() in ['none', 'unknown']:
#             return True
#         return bool(re.match(r'^\d+\s*(hours?|hrs?|minutes?|mins?|days?|weeks?|months?)$', duration, re.IGNORECASE))

#     def check_for_skip(self, step):
#         st.session_state.conversation_state['error_count'][step] = st.session_state.conversation_state['error_count'].get(step, 0) + 1
#         if st.session_state.conversation_state['error_count'][step] >= self.max_errors:
#             return "You're having trouble with this step. Click 'Skip' to start over or try again. 😊"
#         return None

#     def extract_intent(self, user_input):
#         user_input_lower = user_input.lower().strip()
#         cancel_keywords = ['cancel', 'cancle', 'cancellation', 'delete appointment','i want to cancel appointment',]
#         if any(fuzz.ratio(user_input_lower, kw) > 80 or kw in user_input_lower for kw in cancel_keywords):
#             return "cancel"
#         if any(word in user_input_lower for word in ['book', 'appointment', 'doctor', 'schedule','i want to book appointment']):
#             return "book"
#         if re.search(r'(my name is|name is|i am)\s+([A-Za-z\s]+)', user_input_lower):
#             return "name"
#         if any(word in user_input_lower for word in ['pain', 'fever', 'cough', 'anxiety', 'symptom']):
#             return "symptoms"
#         return "greeting"

#     def process_message(self, user_input):
#         user_input = user_input.strip()
#         user_input_lower = user_input.lower()
#         state = st.session_state.conversation_state
#         name = state['patient_data'].get('name', 'friend')
#         intent = self.extract_intent(user_input)

#         if user_input_lower == 'skip':
#             self.reset_conversation()
#             response = f"Conversation reset, {name}. How can I assist you today? 🌟\n1. Booking a new appointment\n2. Canceling an appointment"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response

#         state['last_intent'] = intent

#         try:
#             if intent == "cancel":
#                 return self.handle_cancellation_request()

#             if intent == "name":
#                 match = re.search(r'(my name is|name is|i am)\s+([A-Za-z\s]+)', user_input, re.IGNORECASE)
#                 if match and self.validate_name(match.group(2)):
#                     state['patient_data']['name'] = match.group(2).strip()
#                     name = state['patient_data']['name']
#                     if 'mobile' not in state['patient_data']:
#                         response = f"Thanks, {name}! 😄 Please provide your 10-digit mobile number (e.g., '1234567890')."
#                     else:
#                         response = f"Hi {name}! 😄 How can I assist you? Want to book an appointment or cancel one?"
#                     self.memory.save_context({"input": user_input}, {"output": response})
#                     return response

#             if intent == "symptoms" and state['step'] == '':
#                 state['step'] = 'collect_symptoms'
#                 return self.handle_symptoms(user_input)

#             if intent == "book" or state['step'] == '':
#                 state['step'] = 'collect_symptoms'
#                 response = f"Let's get you an appointment, {name}! 😊 Please describe your symptoms (e.g., chest pain, fever, anxiety):"
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response

#             if state['step'] == 'collect_symptoms':
#                 return self.handle_symptoms(user_input)

#             elif state['step'] == 'collect_duration':
#                 return self.handle_duration(user_input)

#             elif state['step'] == 'collect_history':
#                 return self.handle_medical_history(user_input)

#             elif state['step'] == 'collect_patient_info':
#                 return self.handle_patient_info(user_input)

#             elif state['step'] == 'collect_preferences':
#                 return self.handle_preferences(user_input)

#             elif state['step'] == 'slot_selection':
#                 return self.handle_slot_selection(user_input)

#             elif state['step'] == 'confirmation':
#                 return self.handle_confirmation(user_input_lower)

#             else:
#                 response = f"Sorry, {name}, I'm not sure what you mean. 😊 Want to book or cancel an appointment?"
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response
#         except Exception as e:
#             logging.error(f"Error in process_message: {str(e)}")
#             response = f"Oops, something went wrong, {name}: {str(e)}. Click 'Skip' to start over. 😟"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response

#     def handle_symptoms(self, user_input):
#         name = st.session_state.conversation_state['patient_data'].get('name', 'friend')
#         if not user_input.strip():
#             skip_message = self.check_for_skip('input')
#             response = skip_message or f"Please describe your symptoms, {name} (e.g., chest pain, fever). 😊"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response

#         corrected_symptoms = self.correct_symptoms(user_input)
#         if not corrected_symptoms:
#             skip_message = self.check_for_skip('error')
#             response = skip_message or f"Please provide valid symptoms, {name}. Try again! 🙏"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response

#         st.session_state.conversation_state['patient_data']['symptoms'] = corrected_symptoms
#         st.session_state.conversation_state['step'] = 'collect_duration'
#         st.session_state.conversation_state['error_count']['collect_symptoms'] = 0
#         response = f"Thanks for sharing, {name}. How long have you been experiencing {corrected_symptoms}? (e.g., '2 hours', '3 days', 'none')"
#         self.memory.save_context({"input": user_input}, {"output": response})
#         return response

#     def handle_duration(self, user_input):
#         name = st.session_state.conversation_state['patient_data'].get('name', 'friend')
#         if not user_input.strip():
#             skip_message = self.check_for_skip('collect_duration')
#             response = skip_message or f"Please specify the duration, {name} (e.g., '2 hours', '3 days', 'none'). 😊"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response

#         if not self.validate_duration(user_input):
#             skip_message = self.check_for_skip('collect_duration')
#             response = skip_message or f"Please provide a valid duration, {name} (e.g., '2 hours', '3 days', 'none'). 😊"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response

#         duration = user_input.lower() if user_input.lower() in ['none', 'unknown'] else user_input
#         st.session_state.conversation_state['patient_data']['duration'] = duration
#         st.session_state.conversation_state['step'] = 'collect_history'
#         st.session_state.conversation_state['error_count']['collect_duration'] = 0
#         response = f"Got it, {name}. Do you have any relevant medical history? (e.g., 'diabetes', 'none')"
#         self.memory.save_context({"input": user_input}, {"output": response})
#         return response

#     def handle_medical_history(self, user_input):
#         name = st.session_state.conversation_state['patient_data'].get('name', 'friend')
#         if not user_input.strip():
#             skip_message = self.check_for_skip('collect_history')
#             response = skip_message or f"Please provide your medical history or type 'none', {name}. 😊"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response

#         st.session_state.conversation_state['patient_data']['history'] = user_input.lower() if user_input.lower() == 'none' else user_input
#         st.session_state.conversation_state['step'] = 'collect_patient_info'
#         st.session_state.conversation_state['error_count']['collect_history'] = 0
#         if 'name' not in st.session_state.conversation_state['patient_data']:
#             response = f"Thanks, {name}. Please provide your full name (e.g., 'Kapil Patil'). 😊"
#         elif 'mobile' not in st.session_state.conversation_state['patient_data']:
#             response = f"Thanks, {name}. Please provide your 10-digit mobile number (e.g., '1234567890'). 😊"
#         else:
#             response = self.handle_patient_info("")
#         self.memory.save_context({"input": user_input}, {"output": response})
#         return response

#     def handle_patient_info(self, user_input):
#         state = st.session_state.conversation_state
#         name = state['patient_data'].get('name', 'friend')

#         # Collect name first
#         if 'name' not in state['patient_data']:
#             if not user_input.strip():
#                 skip_message = self.check_for_skip('collect_patient_info_name')
#                 response = skip_message or f"Please provide your full name, {name} (e.g., 'Kapil Patil'). 😊"
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response
#             if not self.validate_name(user_input):
#                 skip_message = self.check_for_skip('collect_patient_info_name')
#                 response = skip_message or f"Please provide a valid full name, {name} (e.g., 'Kapil Patil'). 😊"
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response
#             state['patient_data']['name'] = user_input.strip()
#             name = state['patient_data']['name']
#             response = f"Thanks, {name}! Now, please provide your 10-digit mobile number (e.g., '1234567890'). 😊"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response

#         # Collect mobile if not provided
#         if 'mobile' not in state['patient_data']:
#             if not user_input.strip():
#                 skip_message = self.check_for_skip('collect_patient_info_mobile')
#                 response = skip_message or f"Please provide your 10-digit mobile number, {name} (e.g., '1234567890'). 😊"
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response
#             if not self.validate_mobile(user_input):
#                 skip_message = self.check_for_skip('collect_patient_info_mobile')
#                 response = skip_message or f"Please provide a valid 10-digit mobile number, {name} (e.g., '1234567890'). 😊"
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response
#             state['patient_data']['mobile'] = user_input
#             state['error_count']['collect_patient_info_mobile'] = 0

#         # Proceed to triage if name and mobile are present
#         triage_result = self.run_triage()
#         if triage_result:
#             state['step'] = 'collect_preferences'
#             urgency = triage_result.get('urgency', 'Medium (5/10)')
#             suggested_date = self.suggest_date(urgency)
#             response = f"""Thank you, {name}. Here's the triage assessment for your symptoms:

# **Urgency**: {urgency}
# **Recommendation**: {triage_result.get('recommendation', 'Consult a specialist soon.')}
# **Specialization**: {triage_result.get('specialization', 'General Medicine')}
# **Rationale**: {triage_result.get('rationale', 'Based on your symptoms and history.')}
# **Patient Guidance**: {triage_result.get('guidance', 'Monitor symptoms and follow appointment instructions.')}
# **Alert**: {triage_result.get('alert', 'No immediate alerts.')}

# Please select your preferences below to find an appointment! 🌟"""
#             state['triage_message'] = response
#             if "High" in urgency:
#                 st.warning(f"⚠️ Urgent: {triage_result.get('guidance', 'Call 911 if symptoms worsen.')}")
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response
#         skip_message = self.check_for_skip('collect_patient_info_mobile')
#         response = skip_message or f"Sorry, I couldn't analyze your symptoms, {name}. Try again or click 'Skip'. 🙏"
#         self.memory.save_context({"input": user_input}, {"output": response})
#         return response

#     def run_triage(self):
#         try:
#             triage_input = {
#                 "symptoms": st.session_state.conversation_state['patient_data']['symptoms'],
#                 "duration": st.session_state.conversation_state['patient_data'].get('duration'),
#                 "history": st.session_state.conversation_state['patient_data'].get('history')
#             }
#             triage_result = self.triage_agent.invoke(json.dumps(triage_input))
#             triage_result = {
#                 'urgency': triage_result.get('urgency', 'Medium (5/10)'),
#                 'recommendation': triage_result.get('recommendation', 'Consult a specialist.'),
#                 'specialization': triage_result.get('specialization', 'General Medicine'),
#                 'rationale': triage_result.get('rationale', f"Symptoms: {triage_input['symptoms']} for {triage_input['duration']}."),
#                 'guidance': triage_result.get('guidance', 'Monitor symptoms.'),
#                 'alert': triage_result.get('alert', 'No alerts.')
#             }
#             st.session_state.conversation_state['triage_result'] = triage_result
#             return triage_result
#         except Exception as e:
#             logging.error(f"Triage error: {str(e)}")
#             return None

#     def handle_preferences(self, preferences):
#         name = st.session_state.conversation_state['patient_data'].get('name', 'friend')
#         if isinstance(preferences, str):
#             if preferences.lower() == 'any':
#                 preferences_input = ['any'] * 6
#             else:
#                 preferences_input = [pref.strip() for pref in preferences.split(',')]
#                 preferences_input += ['any'] * (6 - len(preferences_input))
#         else:
#             preferences_input = preferences

#         date_pref = None
#         time_pref = None
#         gender_pref = "Any"
#         location_pref = "Any"
#         type_pref = "Any"
#         insurance_pref = "Any"

#         if preferences_input[0].lower() != 'any':
#             validated_date = self.validate_date(preferences_input[0])
#             if not validated_date:
#                 skip_message = self.check_for_skip('collect_preferences')
#                 response = skip_message or f"Invalid date, {name}. Use DD-MM-YYYY (e.g., '{self.suggest_date(st.session_state.conversation_state['triage_result'].get('urgency', ''))}'). 😊"
#                 self.memory.save_context({"input": str(preferences_input)}, {"output": response})
#                 return response
#             date_pref = validated_date

#         if preferences_input[1].lower() != 'any':
#             if not self.validate_time(preferences_input[1]):
#                 skip_message = self.check_for_skip('collect_preferences')
#                 response = skip_message or f"Invalid time, {name}. Use HH:MM (e.g., '14:30') or 'any'. 😊"
#                 self.memory.save_context({"input": str(preferences_input)}, {"output": response})
#                 return response
#             time_pref = preferences_input[1]

#         if preferences_input[2].lower() != 'any':
#             if preferences_input[2].title() not in self.gender_options:
#                 skip_message = self.check_for_skip('collect_preferences')
#                 response = skip_message or f"Invalid gender, {name}. Choose from {', '.join(self.gender_options)}. 😊"
#                 self.memory.save_context({"input": str(preferences_input)}, {"output": response})
#                 return response
#             gender_pref = preferences_input[2].title()

#         if preferences_input[3].lower() != 'any':
#             locations = self.get_locations()
#             if preferences_input[3].title() not in locations:
#                 skip_message = self.check_for_skip('collect_preferences')
#                 response = skip_message or f"Invalid location, {name}. Choose from {', '.join(locations)}. 😊"
#                 self.memory.save_context({"input": str(preferences_input)}, {"output": response})
#                 return response
#             location_pref = preferences_input[3].title()

#         if preferences_input[4].lower() != 'any':
#             if preferences_input[4].title() not in self.appointment_types:
#                 skip_message = self.check_for_skip('collect_preferences')
#                 response = skip_message or f"Invalid appointment type, {name}. Choose from {', '.join(self.appointment_types)}. 😊"
#                 self.memory.save_context({"input": str(preferences_input)}, {"output": response})
#                 return response
#             type_pref = preferences_input[4].title()

#         if preferences_input[5].lower() != 'any':
#             if preferences_input[5].title() not in self.insurance_options:
#                 skip_message = self.check_for_skip('collect_preferences')
#                 response = skip_message or f"Invalid insurance, {name}. Choose from {', '.join(self.insurance_options)}. 😊"
#                 self.memory.save_context({"input": str(preferences_input)}, {"output": response})
#                 return response
#             insurance_pref = preferences_input[5].title()

#         st.session_state.conversation_state['patient_data'].update({
#             'date': date_pref,
#             'preferred_time': time_pref,
#             'gender': gender_pref,
#             'location': location_pref,
#             'appointment_type': type_pref,
#             'insurance': insurance_pref
#         })

#         scheduling_result = self.run_scheduling()
#         if scheduling_result:
#             st.session_state.conversation_state['step'] = 'slot_selection'
#             st.session_state.conversation_state['error_count']['collect_preferences'] = 0
#             response = self.format_available_slots(scheduling_result)
#             self.memory.save_context({"input": str(preferences_input)}, {"output": response})
#             return response
#         skip_message = self.check_for_skip('collect_preferences')
#         response = skip_message or f"No slots found, {name}. Try different preferences or 'any'. 😊"
#         self.memory.save_context({"input": str(preferences_input)}, {"output": response})
#         return response

#     def run_scheduling(self):
#         try:
#             triage_result = st.session_state.conversation_state.get('triage_result')
#             patient_data = st.session_state.conversation_state['patient_data']
#             scheduling_input = {
#                 "specialization": triage_result.get('specialization', 'Any'),
#                 "date": patient_data.get('date'),
#                 "is_telehealth": None if patient_data.get('appointment_type') == 'Any' else (patient_data.get('appointment_type') == 'Telehealth'),
#                 "gender": patient_data.get('gender', 'Any'),
#                 "location": None if patient_data.get('location') == 'Any' else patient_data.get('location'),
#                 "is_insurance": None if patient_data.get('insurance') == 'Any' else (patient_data.get('insurance') == 'Yes'),
#                 "urgency": triage_result.get('urgency', 'Medium (5/10)')
#             }
#             scheduling_result = self.scheduling_agent.invoke(
#                 json.dumps(scheduling_input),
#                 preferred_time=patient_data.get('preferred_time', None)
#             )
#             if isinstance(scheduling_result, list):
#                 scheduling_result = sorted(
#                     scheduling_result,
#                     key=lambda x: (
#                         datetime.strptime(x.get('appointment', '').split(' on ')[1], '%Y-%m-%d') if ' on ' in x.get('appointment', '') else datetime.max,
#                         x.get('time', '23:59')
#                     )
#                 )[:3]
#             st.session_state.conversation_state['scheduling_result'] = scheduling_result
#             return scheduling_result
#         except Exception as e:
#             logging.error(f"Scheduling error: {str(e)}")
#             return None

#     def format_available_slots(self, slots):
#         name = st.session_state.conversation_state['patient_data'].get('name', 'friend')
#         if not slots or isinstance(slots, dict) and "error" in slots:
#             response = f"No available slots found, {name}. Try different preferences or select 'any'. 😊"
#             st.session_state.conversation_state['step'] = 'collect_preferences'
#             return response + "\n\nPlease select different preferences below to try again. 😊"

#         response = f"Here are the top 3 available slots, {name}:\n\n"
#         for i, slot in enumerate(slots, 1):
#             appointment = slot.get('appointment', '')
#             location = slot.get('location', '')
#             appointment_type = slot.get('type', '')
#             time = slot.get('time', 'Not specified')
#             slot_id = slot.get('slot_id')
#             response += f"**Option {i} (Slot ID: {slot_id})**:\n"
#             response += f"- {appointment}\n"
#             response += f"- Location: {location}\n"
#             if appointment_type:
#                 response += f"- Type: {appointment_type}\n"
#             response += f"- Time: {time}\n\n"
#         response += f"Which slot would you like to confirm, {name}? Please select an option below:"
#         return response

#     def handle_slot_selection(self, user_input):
#         name = st.session_state.conversation_state['patient_data'].get('name', 'friend')
#         try:
#             slot_number = int(user_input.strip()) - 1
#             scheduling_result = st.session_state.conversation_state['scheduling_result']
#             if 0 <= slot_number < len(scheduling_result):
#                 selected_slot = scheduling_result[slot_number]
#                 st.session_state.conversation_state['selected_slot'] = selected_slot
#                 st.session_state.conversation_state['step'] = 'confirmation'
#                 st.session_state.conversation_state['error_count']['slot_selection'] = 0
#                 appointment = selected_slot.get('appointment', '')
#                 location = selected_slot.get('location', '')
#                 appointment_type = selected_slot.get('type', '')
#                 slot_id = selected_slot.get('slot_id')
#                 instructions = selected_slot.get('instructions', 'Arrive 15 minutes early.')
#                 response = f"""Awesome pick, {name}! You've selected:

# **Appointment**: {appointment} (30-minute consultation)
# **Location**: {location}
# **Type**: {appointment_type or 'Not specified'}
# **Slot ID**: {slot_id}
# **Instructions**: {instructions}

# Please confirm by clicking 'Confirm' or 'Cancel' to go back."""
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response
#             skip_message = self.check_for_skip('slot_selection')
#             response = skip_message or f"Please select a valid option, {name}. 😊"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response
#         except ValueError:
#             skip_message = self.check_for_skip('slot_selection')
#             response = skip_message or f"Please enter a number, {name} (e.g., '1'). 😊"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response

#     def handle_confirmation(self, user_input):
#         name = st.session_state.conversation_state['patient_data'].get('name', 'friend')
#         if user_input.lower() in ['yes', 'y', 'confirm', 'ok']:
#             return self.confirm_appointment()
#         elif user_input.lower() in ['no', 'n', 'cancel']:
#             self.reset_conversation()
#             response = f"No worries, {name}, I've cancelled the booking. Can I help with anything else? 😊"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response
#         skip_message = self.check_for_skip('confirmation')
#         response = skip_message or f"Please select 'Confirm' or 'Cancel', {name}. 😊"
#         self.memory.save_context({"input": user_input}, {"output": response})
#         return response

#     def confirm_appointment(self):
#         name = st.session_state.conversation_state['patient_data'].get('name', 'patient')
#         try:
#             selected_slot = st.session_state.conversation_state['selected_slot']
#             patient_data = st.session_state.conversation_state['patient_data']
#             slot_id = selected_slot.get('slot_id')
#             logging.info(f"Confirming appointment for slot: {slot_id}, selected_slot: {selected_slot}")

#             # Check if slot_id already exists in appointments
#             conn = self.get_db_connection()
#             if not conn:
#                 logging.error("Failed to connect to database for appointment check")
#                 response = f"Booking error, {name}: Unable to verify slot. 😟 Try again or click 'Skip'."
#                 self.memory.save_context({"input": "confirm"}, {"output": response})
#                 return response
#             try:
#                 with conn.cursor() as cur:
#                     cur.execute("SELECT patient_id FROM appointments WHERE slot_id = %s", (slot_id,))
#                     existing_appointment = cur.fetchone()
#                 if existing_appointment:
#                     logging.warning(f"Slot {slot_id} already booked")
#                     response = f"Booking error, {name}: Slot {slot_id} is already booked. 😟 Please select another slot or click 'Skip'."
#                     self.memory.save_context({"input": "confirm"}, {"output": response})
#                     return response
#             except Exception as e:
#                 logging.error(f"Error checking existing appointment: {str(e)}")
#                 response = f"Booking error, {name}: Unable to verify slot. 😟 Try again or click 'Skip'."
#                 self.memory.save_context({"input": "confirm"}, {"output": response})
#                 return response
#             finally:
#                 conn.close()

#             # Validate slot availability
#             if not self.check_slot_status(slot_id):
#                 response = f"Booking error, {name}: Slot {slot_id} is not available. 😟 Try again or click 'Skip'."
#                 self.memory.save_context({"input": "confirm"}, {"output": response})
#                 return response

#             # Extract date and time from slot
#             date_str = selected_slot.get('date', '')
#             time_str = selected_slot.get('time', '')
#             if not date_str or not time_str:
#                 logging.error(f"Missing date or time in selected_slot: {selected_slot}")
#                 response = f"Booking error, {name}: Invalid slot details. 😟 Try again or click 'Skip'."
#                 self.memory.save_context({"input": "confirm"}, {"output": response})
#                 return response

#             # Validate time format
#             try:
#                 if time_str.lower() != 'any':
#                     if re.match(r'^\d{2}:\d{2}$', time_str):
#                         time_formatted = time_str
#                     else:
#                         time_obj = datetime.strptime(time_str, '%I:%M %p')
#                         time_formatted = time_obj.strftime('%H:%M')
#                 else:
#                     time_formatted = '09:00'  # Default time if 'any'
#             except ValueError as e:
#                 logging.error(f"Invalid time format: {time_str}. Error: {str(e)}")
#                 response = f"Booking error, {name}: Invalid time format: {time_str}. Expected HH:MM. 😟 Try again or click 'Skip'."
#                 self.memory.save_context({"input": "confirm"}, {"output": response})
#                 return response

#             appointment_details = {
#                 "patient_id": str(uuid.uuid4()),
#                 "dr_id": selected_slot.get('dr_id', 'Unknown'),
#                 "branch_id": selected_slot.get('branch_id', 'Unknown'),
#                 "patient_name": patient_data.get('name', 'Unknown'),
#                 "patient_mobile_number": patient_data.get('mobile', 'Unknown'),
#                 "date": date_str,
#                 "time": time_formatted,
#                 "symptoms": patient_data.get('symptoms', 'Not specified'),
#                 "slot_id": slot_id
#             }

#             # Validate appointment details
#             if not all([appointment_details[key] != 'Unknown' for key in ['dr_id', 'branch_id', 'patient_name', 'patient_mobile_number']]):
#                 logging.error(f"Invalid appointment details: {appointment_details}")
#                 response = f"Booking error, {name}: Missing required information. 😟 Try again or click 'Skip'."
#                 self.memory.save_context({"input": "confirm"}, {"output": response})
#                 return response

#             # Invoke appointment manager
#             try:
#                 appointment_result = appointment_manager(json.dumps(appointment_details))
#                 if isinstance(appointment_result, dict) and "error" in appointment_result:
#                     logging.error(f"Appointment manager error: {appointment_result['error']}")
#                     response = f"Booking error, {name}: {appointment_result['error']}. 😟 Try again or click 'Skip'."
#                     self.memory.save_context({"input": "confirm"}, {"output": response})
#                     return response
#             except Exception as e:
#                 logging.error(f"Appointment manager invocation failed: {str(e)}")
#                 response = f"Booking error, {name}: {str(e)}. 😟 Try again or click 'Skip'."
#                 self.memory.save_context({"input": "confirm"}, {"output": response})
#                 return response

#             # Insert into appointments table
#             if not self.insert_appointment(appointment_details):
#                 response = f"Booking error, {name}: Failed to record appointment in database. 😟 Try again later."
#                 self.memory.save_context({"input": "confirm"}, {"output": response})
#                 return response

#             # Send notification
#             notification_result = {}
#             try:
#                 notification_result = self.notification_agent.invoke(json.dumps(selected_slot))
#                 st.session_state.conversation_state['notification_result'] = notification_result
#             except Exception as e:
#                 logging.error(f"Notification error: {str(e)}")
#                 notification_result = {'sms_message': 'Failed to send SMS', 'email_message': 'Failed to send email'}

#             location = selected_slot.get('location', '')
#             appointment_type = selected_slot.get('type', '')
#             instructions = selected_slot.get('instructions', 'Arrive 15 minutes early.')
#             if selected_slot.get('is_insurance', False):
#                 instructions += " Please bring your insurance card."

#             ehr = f"EHR updated: {name} booked for {selected_slot.get('appointment', '')}."
#             reminder = f"SMS reminder scheduled for {name} at 6 PM today."

#             # Display success message with details in a formatted box
#             success_message = f"""🎉 Appointment Successfully Confirmed!

# **Patient Name**: {name}
# **Appointment**: {selected_slot.get('appointment', '')}
# **Location**: {location}
# **Type**: {appointment_type or 'Not specified'}
# **Date**: {date_str}
# **Time**: {time_formatted}
# **Slot ID**: {slot_id}
# **Symptoms**: {patient_data.get('symptoms', 'Not specified')}
# **Instructions**: {instructions}
# **Notifications**:
# - SMS: {notification_result.get('sms_message', 'Sent')}
# - Email: {notification_result.get('email_message', 'Sent')}
# - Reminder: {reminder}
# **System Updates**: {ehr}

# You're all set, {name}! 😄 Need help with anything else?"""
#             st.success(success_message)
#             self.memory.save_context({"input": "confirm"}, {"output": success_message})
            

#             # Clear chat history and reset conversation
#             st.session_state.conversation_state['chat_history'].clear()
#             self.reset_conversation()
#             return success_message

#         except Exception as e:
#             logging.error(f"Error confirming appointment: {str(e)}")
#             response = f"Sorry, {name}, something went wrong: {str(e)}. 🙏 Click 'Skip' to start over."
#             self.memory.save_context({"input": "confirm"}, {"output": response})
#             return response

#     def handle_cancellation_request(self):
#         name = st.session_state.conversation_state['patient_data'].get('name', '')
#         st.session_state.conversation_state['step'] = 'cancellation'
#         response = f"Let's cancel your appointment, {name}. 😊 Please provide your slot ID (e.g., 'SLOT454945'):"
#         self.memory.save_context({"input": "cancel"}, {"output": response})
#         return response

#     def handle_cancellation(self, user_input):
#         name = st.session_state.conversation_state['patient_data'].get('name', 'friend')
#         try:
#             slot_id = user_input.strip()
#             if not slot_id:
#                 skip_message = self.check_for_skip('cancellation')
#                 response = skip_message or f"Please provide a valid slot ID, {name}. 😊"
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response

#             # Check if slot_id exists in appointments
#             conn = self.get_db_connection()
#             if not conn:
#                 logging.error("Failed to connect to database for appointment check")
#                 response = f"Error checking appointment, {name}. 😟 Try again later."
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response
#             try:
#                 with conn.cursor() as cur:
#                     cur.execute(
#                         """
#                         SELECT patient_id, branch_id, patient_name, patient_mobile_number, date, time, symptoms
#                         FROM appointments
#                         WHERE slot_id = %s
#                         """,
#                         (slot_id,)
#                     )
#                     appointment = cur.fetchone()
#                 conn.close()
#                 if not appointment:
#                     skip_message = self.check_for_skip('cancellation')
#                     response = skip_message or f"No appointment found for slot {slot_id}, {name}. 😊 Please check the slot ID."
#                     self.memory.save_context({"input": user_input}, {"output": response})
#                     return response

#                 # Appointment found, prepare details
#                 appointment_details = {
#                     'patient_id': appointment[0],
#                     'branch_id': appointment[1],
#                     'patient_name': appointment[2],
#                     'patient_mobile_number': appointment[3],
#                     'date': appointment[4],
#                     'time': appointment[5],
#                     'symptoms': appointment[6]
#                 }
#             except Exception as e:
#                 logging.error(f"Error querying appointments: {str(e)}")
#                 response = f"Error checking appointment, {name}: {str(e)}. 😟 Try again later."
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response

#             # Proceed with cancellation
#             cancellation_details = {"slot_id": slot_id}
#             try:
#                 cancellation_result = cancellation_manager_by_slot(json.dumps(cancellation_details))
#                 if isinstance(cancellation_result, dict) and "error" in cancellation_result:
#                     logging.error(f"Cancellation error: {cancellation_result['error']}")
#                     skip_message = self.check_for_skip('cancellation')
#                     response = skip_message or f"Error cancelling, {name}: {cancellation_result['error']}. 😟"
#                     self.memory.save_context({"input": user_input}, {"output": response})
#                     return response
#             except Exception as e:
#                 logging.error(f"Cancellation manager invocation failed: {str(e)}")
#                 response = f"Error cancelling, {name}: {str(e)}. 😟 Try again later."
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response

#             # Insert cancellation record
#             if not self.insert_cancellation(slot_id, appointment_details):
#                 response = f"Error recording cancellation, {name}. 😟 Try again later."
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response

#             # Display success message with details in a formatted box
#             success_message = f"""🎉 Appointment Successfully Cancelled!

# **Patient Name**: {appointment_details.get('patient_name', name)}
# **Slot ID**: {slot_id}
# **Date**: {appointment_details.get('date', 'N/A')}
# **Time**: {appointment_details.get('time', 'N/A')}
# **Symptoms**: {appointment_details.get('symptoms', 'N/A')}
# **Branch**: {appointment_details.get('branch_id', 'N/A')}
# **Cancellation Time**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
# **Status**: Cancelled

# Need help booking a new appointment or something else? 😄"""
#             st.success(success_message)
#             self.memory.save_context({"input": user_input}, {"output": success_message})

#             # Clear chat history and reset conversation
#             st.session_state.conversation_state['chat_history'].clear()
#             self.reset_conversation()
#             return success_message
#         except Exception as e:
#             logging.error(f"Error cancelling appointment: {str(e)}")
#             skip_message = self.check_for_skip('cancellation')
#             response = skip_message or f"Error cancelling, {name}: {str(e)}. 😟"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response

#     def reset_conversation(self):
#         st.session_state.conversation_state = {
#             'step': '',
#             'patient_data': {},
#             'triage_result': None,
#             'scheduling_result': None,
#             'selected_slot': None,
#             'appointment_result': None,
#             'notification_result': None,
#             'error_count': {},
#             'chat_history': [],
#             'triage_message': None,
#             'last_intent': None
#         }
#         self.memory.clear()

# def main():
#     st.set_page_config(page_title="HealthConnect - Intelligent Appointment System", page_icon="🏥", layout="wide")
#     logging.info("Rendering main UI")
#     st.title("HealthConnect - Your Smart Healthcare Assistant")
#     st.markdown("Hey there! I'm HealthConnect, ready to make your doctor appointments a breeze. Let’s dive in! 😄")

#     if 'conversation_state' not in st.session_state:
#         st.session_state.conversation_state = {
#             'step': '',
#             'patient_data': {},
#             'triage_result': None,
#             'scheduling_result': [],
#             'selected_slot': None,
#             'appointment_result': None,
#             'notification_result': None,
#             'error_count': {},
#             'chat_history': [],
#             'triage_message': None,
#             'last_intent': None
#         }

#     st.markdown("""
#     <style>
#         .user-message {
#             background-color: #1976d2;
#             color: white;
#             border-radius: 10px;
#             padding: 10px;
#             margin: 10px 0;
#             max-width: 70%;
#             float: right;
#             clear: both;
#         }
#         .bot-message {
#             background-color: #f5f5f5;
#             color: #333;
#             border-radius: 10px;
#             padding: 10px;
#             margin: 10px 0;
#             max-width: 70%;
#             float: left;
#             clear: both;
#         }
#         .stButton>button {
#             background-color: #4CAF50;
#             color: white;
#             border-radius: 5px;
#             margin-right: 5px;
#         }
#         .success-box {
#             border: 2px solid #4CAF50;
#             background-color: #e8f5e9;
#             padding: 15px;
#             border-radius: 10px;
#             margin: 10px 0;
#         }
#     </style>
#     """, unsafe_allow_html=True)
#     logging.info("CSS applied")

#     chatbot = HealthcareChatbot()
#     state = st.session_state.conversation_state

#     # Top bar for Quit button
#     with st.container():
#         st.button("Quit", on_click=lambda: (
#             state['chat_history'].append(("bot", "Thanks for visiting HealthConnect! 😊 Take care!")),
#             chatbot.reset_conversation(),
#             st.rerun()
#         ))

#     # Main content area
#     with st.container():
#         # Triage message
#         with st.container():
#             if state['triage_message']:
#                 st.markdown(f'<div class="bot-message">HealthConnect: {state["triage_message"]}</div>', unsafe_allow_html=True)

#         # Preferences form
#         with st.container():
#             if state['step'] == 'collect_preferences':
#                 logging.info("Rendering preferences form")
#                 st.subheader("Pick Your Appointment Details")
#                 with st.form(key="preferences_form", clear_on_submit=True):
#                     suggested_date = chatbot.suggest_date(state['triage_result'].get('urgency', ''))
#                     date_obj = datetime.strptime(suggested_date, "%d-%m-%Y")
#                     date = st.date_input("Preferred Date", value=date_obj, min_value=datetime.now().date())
#                     time = st.text_input("Preferred Time (HH:MM or 'any')", value="any")
#                     gender = st.selectbox("Doctor Gender", options=chatbot.gender_options)
#                     location = st.selectbox("Location", options=chatbot.get_locations())
#                     appointment_type = st.selectbox("Appointment Type", options=chatbot.appointment_types)
#                     insurance = st.selectbox("Insurance", options=chatbot.insurance_options)
#                     submit_prefs = st.form_submit_button("Find Slots")
#                     if submit_prefs:
#                         date_str = date.strftime("%d-%m-%Y") if date else ""
#                         logging.info(f"Preferences: {date_str}, {time}, {gender}, {location}, {appointment_type}, {insurance}")
#                         prefs_input = [date_str, time, gender, location, appointment_type, insurance]
#                         try:
#                             with st.spinner("Searching for slots..."):
#                                 response = chatbot.handle_preferences(prefs_input)
#                             state['chat_history'].append(("user", f"{date_str}, {time}, {gender}, {location}, {appointment_type}, {insurance}"))
#                             state['chat_history'].append(("bot", response))
#                             state['triage_message'] = None
#                             st.rerun()
#                         except Exception as e:
#                             logging.error(f"Error handling preferences: {str(e)}")
#                             st.error(f"Oops! Something went wrong: {str(e)}.")

#         # Chat history and input
#         with st.container():
#             logging.info("Rendering chat history and input form")
#             for sender, message in state['chat_history']:
#                 st.markdown(f'<div class="{sender}-message">{message}</div>', unsafe_allow_html=True)

#             # Input form
#             with st.form(key="user_input_form", clear_on_submit=True):
#                 user_input = st.text_input("Chat with HealthConnect", placeholder="E.g., 'I need to cancel' or 'Book an appointment'")
#                 col1, col2 = st.columns(2)
#                 submit_clicked = col1.form_submit_button("Submit")
#                 skip_clicked = col2.form_submit_button("Skip")

#                 if submit_clicked and user_input:
#                     logging.info(f"User input: {user_input}")
#                     try:
#                         with st.spinner("Processing..."):
#                             st.progress(0.3, text="Understanding your request...")
#                             import time
#                             time.sleep(0.5)
#                             st.progress(1.0, text="Done!")
#                             if state['step'] == 'cancellation':
#                                 response = chatbot.handle_cancellation(user_input)
#                             else:
#                                 response = chatbot.process_message(user_input)
#                             state['chat_history'].append(("user", user_input))
#                             state['chat_history'].append(("bot", response))
#                             state['triage_message'] = None
#                             st.rerun()
#                     except Exception as e:
#                         logging.error(f"Error processing input: {e}")
#                         st.error(f"Sorry, error: {e}. Click 'Skip' to try again.")

#         # Slot selection
#         with st.container():
#             if state['step'] == 'slot_selection' and 'scheduling_result' in state:
#                 logging.info("Rendering slot selection")
#                 st.subheader("Choose Your Slot")
#                 for i, slot in enumerate(state['scheduling_result'], 1):
#                     slot_label = f"Slot {i}: {slot.get('appointment', '')}, {slot.get('location', '')}, {slot.get('type', '')}, {slot.get('time', 'Not specified')}"
#                     if st.button(slot_label, key=f"slot_{i}"):
#                         logging.info(f"Slot {i} selected")
#                         try:
#                             with st.spinner("Processing slot..."):
#                                 response = chatbot.handle_slot_selection(str(i))
#                             state['chat_history'].append(("user", f"Slot {i}"))
#                             state['chat_history'].append(("bot", response))
#                             st.rerun()
#                         except Exception as e:
#                             logging.error(f"Error processing slot: {e}")
#                             st.error(f"Error selecting slot: {e}. Try again.")

#         # Confirmation buttons
#         with st.container():
#             if state['step'] == 'confirmation':
#                 logging.info("Rendering confirmation")
#                 st.subheader("Confirm Your Appointment")
#                 col1, col2 = st.columns(2)
#                 with col1:
#                     if st.button("Confirm"):
#                         logging.info("Confirm button clicked")
#                         try:
#                             with st.spinner("Confirming appointment..."):
#                                 response = chatbot.handle_confirmation("yes")
#                             state['chat_history'].append(("user", "Confirm"))
#                             state['chat_history'].append(("bot", response))
#                             st.rerun()
#                         except Exception as e:
#                             logging.error(f"Error confirming booking: {e}")
#                             st.error(f"Sorry, error: {e}")
#                 with col2:
#                     if st.button("Cancel"):
#                         logging.info("Cancel button clicked")
#                         try:
#                             with st.spinner("Canceling selection..."):
#                                 response = chatbot.handle_confirmation("no")
#                             state['chat_history'].append(("user", "Cancel"))
#                             state['chat_history'].append(("bot", response))
#                             st.rerun()
#                         except Exception as e:
#                             logging.error(f"Error canceling selection: {e}")
#                             st.error(f"Sorry, error: {e}")

# if __name__ == "__main__":
#     main()










# import sys
# import os
# sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# import json
# from datetime import datetime, timedelta
# import pandas as pd
# import re
# import psycopg2
# from dotenv import load_dotenv
# from app.agents.triage_agent import create_triage_agent
# from app.agents.scheduling_agent import create_scheduling_agent
# from app.agents.notification_agent import create_notification_agent
# from app.tools.appointment_manager import appointment_manager
# from app.tools.cancellation_manager import cancellation_manager_by_slot
# from app.config.llm_config import llm
# import logging
# import streamlit as st
# from langchain.prompts import ChatPromptTemplate
# from langchain.memory import ConversationBufferMemory
# from langchain.schema import HumanMessage, SystemMessage, AIMessage
# from fuzzywuzzy import fuzz
# import uuid

# load_dotenv()

# # Configure logging
# logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# class HealthcareChatbot:
#     def __init__(self):
#         self.triage_agent = create_triage_agent()
#         self.scheduling_agent = create_scheduling_agent()
#         self.notification_agent = create_notification_agent()
#         self.time_options = ["any"]
#         self.appointment_types = ["Any", "In-person", "Telehealth"]
#         self.gender_options = ["Any", "Male", "Female"]
#         self.insurance_options = ["Any", "Yes", "No"]
#         self.max_errors = 3

#         # LangChain setup
#         self.memory = ConversationBufferMemory(return_messages=True)
#         self.prompt_template = ChatPromptTemplate.from_messages([
#             SystemMessage(content="""You are HealthConnect, an intelligent and empathetic AI for doctor appointment scheduling. Follow these instructions precisely:
#             - Use a professional, warm tone with emojis (😊, 🌟, ⚠️) for engagement.
#             - Personalize responses with the user's name (e.g., 'Dear Kapil').
#             - Accurately classify user intent (book, cancel, name, symptoms) even with misspellings (e.g., 'cancle' → cancel).
#             - For booking: Collect symptoms, duration, history, name, mobile, then triage and schedule.
#             - For cancellation: Prompt for slot ID and process immediately.
#             - Provide structured outputs for triage (urgency, recommendation, rationale, guidance, alert) and booking (appointment, location, type, instructions, slot ID).
#             - After confirmation, clear chat history and reset state.
#             - Handle errors gracefully with 'Click Skip to start over' messages.
#             - Use conversation history, user data, and agent results to craft context-aware responses.
#             - Avoid medical advice beyond triage guidance."""),
#             ("human", "{history}"),
#             ("human", "Current input: {input}\nUser data: {user_data}\nTriage result: {triage_result}\nScheduling result: {scheduling_result}")
#         ])

#     def get_db_connection(self):
#         try:
#             return psycopg2.connect(
#                 user=os.getenv('DB_USER'),
#                 password=os.getenv('DB_PASSWORD'),
#                 host=os.getenv('DB_HOST'),
#                 port=os.getenv('DB_PORT'),
#                 database=os.getenv('DB_NAME')
#             )
#         except Exception as e:
#             logging.error(f"Database connection error: {str(e)}")
#             return None

#     def check_slot_status(self, slot_id):
#         conn = self.get_db_connection()
#         if not conn:
#             logging.error("Failed to connect to database for slot status check")
#             return False
#         try:
#             with conn.cursor() as cur:
#                 cur.execute("SELECT status FROM slots WHERE slot_id = %s", (slot_id,))
#                 result = cur.fetchone()
#                 if result and result[0] == 'Available':
#                     return True
#                 logging.warning(f"Slot {slot_id} is not available or does not exist")
#                 return False
#         except Exception as e:
#             logging.error(f"Error checking slot status: {str(e)}")
#             return False
#         finally:
#             conn.close()

#     def insert_appointment(self, appointment_details):
#         conn = self.get_db_connection()
#         if not conn:
#             logging.error("Failed to connect to database for appointment insertion")
#             return False
#         try:
#             # Validate required fields
#             patient_id = appointment_details.get('patient_id')
#             dr_id = appointment_details.get('dr_id')
#             branch_id = appointment_details.get('branch_id')
#             patient_name = appointment_details.get('patient_name')
#             patient_mobile = appointment_details.get('patient_mobile_number')
#             date = appointment_details.get('date')
#             time = appointment_details.get('time')
#             symptoms = appointment_details.get('symptoms')
#             slot_id = appointment_details.get('slot_id')
#             if not all([patient_id, dr_id, branch_id, patient_name, patient_mobile, date, time, symptoms, slot_id]):
#                 logging.error(f"Missing required appointment fields: {appointment_details}")
#                 return False
#             with conn.cursor() as cur:
#                 cur.execute(
#                     """
#                     INSERT INTO appointments (patient_id, dr_id, branch_id, patient_name, patient_mobile_number, date, time, symptoms, slot_id)
#                     VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
#                     """,
#                     (patient_id, dr_id, branch_id, patient_name, patient_mobile, date, time, symptoms, slot_id)
#                 )
#                 conn.commit()
#             logging.info(f"Appointment inserted for {patient_name}, slot {slot_id}")
#             return True
#         except Exception as e:
#             logging.error(f"Error inserting appointment: {str(e)}")
#             return False
#         finally:
#             conn.close()

#     def insert_cancellation(self, slot_id, appointment_details):
#         conn = self.get_db_connection()
#         if not conn:
#             logging.error("Failed to connect to database for cancellation insertion")
#             return False
#         try:
#             # Generate a new patient_id for the cancellation record
#             patient_id = str(uuid.uuid4())
#             # Extract details from appointment
#             patient_name = appointment_details.get('patient_name', 'Unknown')
#             patient_mobile = appointment_details.get('patient_mobile_number', 'Unknown')
#             branch_id = appointment_details.get('branch_id')
#             date = appointment_details.get('date')
#             time = appointment_details.get('time')
#             symptoms = appointment_details.get('symptoms')
#             cancellation_time = datetime.now()
#             with conn.cursor() as cur:
#                 cur.execute(
#                     """
#                     INSERT INTO cancelled_appointments (patient_id, branch_id, patient_name, patient_mobile_number, date, time, symptoms, cancellation_time)
#                     VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
#                     """,
#                     (patient_id, branch_id, patient_name, patient_mobile, date, time, symptoms, cancellation_time)
#                 )
#                 conn.commit()
#             logging.info(f"Cancellation recorded for {patient_name}, slot {slot_id}")
#             return True
#         except Exception as e:
#             logging.error(f"Error inserting cancellation: {str(e)}")
#             return False
#         finally:
#             conn.close()
            
            
#     def save_incomplete_appointment(self):
#         """Save incomplete appointment info to the database."""
#         state = st.session_state.conversation_state
#         patient_data = state.get('patient_data', {})
#         if not patient_data:
#             return
            
#         try:
#             conn = self.get_db_connection()
#             if not conn:
#                 logging.error("Failed to connect to DB for incomplete appointment")
#                 return
#             with conn.cursor() as cur:
#                 cur.execute(
#                     """
#                     INSERT INTO incomplete_appointments (patient_name, patient_mobile, symptoms, duration, history)
#                     VALUES (%s, %s, %s, %s, %s)
#                     """,
#                     (
#                         patient_data.get('name', ''),
#                         patient_data.get('mobile', ''),
#                         patient_data.get('symptoms', ''),
#                         patient_data.get('duration', ''),
#                         patient_data.get('history', '')
#                     )
#                 )
#                 conn.commit()
#             logging.info(f"Incomplete appointment saved for {patient_data.get('name', '')}")
#         except Exception as e:
#             logging.error(f"Error saving incomplete appointment: {str(e)}")
#         finally:
#             if 'conn' in locals():
#                 conn.close()

#     def get_locations(self):
#         conn = self.get_db_connection()
#         if not conn:
#             return ["Any"]
#         try:
#             with conn.cursor() as cur:
#                 cur.execute('SELECT DISTINCT branch_name FROM branches')
#                 locations = [row[0].replace("Shri Hospital - ", "") for row in cur.fetchall()]
#             return ["Any"] + sorted(locations)
#         except Exception as e:
#             logging.error(f"Error fetching locations: {str(e)}")
#             return ["Any"]
#         finally:
#             conn.close()

#     def correct_symptoms(self, text):
#         try:
#             prompt = f"Correct typos in the symptom description and return the corrected text. If not a valid medical symptom, return 'Invalid symptoms': {text}"
#             response = llm.invoke(prompt)
#             corrected = response.content.strip()
#             return corrected if corrected != "Invalid symptoms" else None
#         except Exception as e:
#             logging.error(f"Symptom correction error: {str(e)}")
#             return None

#     def validate_date(self, date_str):
#         try:
#             date_obj = datetime.strptime(date_str, "%d-%m-%Y")
#             if date_obj.date() < datetime.now().date():
#                 return False
#             return date_obj.strftime("%Y-%m-%d")
#         except ValueError:
#             return False

#     def validate_time(self, time_str):
#         if time_str.lower() == 'any':
#             return True
#         try:
#             datetime.strptime(time_str, '%H:%M')
#             return True
#         except ValueError:
#             return False

#     def suggest_date(self, urgency):
#         today = datetime.now()
#         if "High" in urgency:
#             return today.strftime("%d-%m-%Y")
#         elif "Moderate" in urgency:
#             return (today + timedelta(days=1)).strftime("%d-%m-%Y")
#         else:
#             return (today + timedelta(days=3)).strftime("%d-%m-%Y")

#     def validate_mobile(self, mobile):
#         return bool(re.match(r'^\d{10}$', mobile))

#     def validate_name(self, name):
#         return bool(re.match(r'^[A-Za-z\s]{2,}\s+[A-Za-z\s]{2,}$', name))

#     def validate_duration(self, duration):
#         if duration.lower() in ['none', 'unknown']:
#             return True
#         return bool(re.match(r'^\d+\s*(hours?|hrs?|minutes?|mins?|days?|weeks?|months?)$', duration, re.IGNORECASE))

#     def check_for_skip(self, step):
#         st.session_state.conversation_state['error_count'][step] = st.session_state.conversation_state['error_count'].get(step, 0) + 1
#         if st.session_state.conversation_state['error_count'][step] >= self.max_errors:
#             return "You're having trouble with this step. Click 'Skip' to start over or try again. 😊"
#         return None

#     def extract_intent(self, user_input):
#         user_input_lower = user_input.lower().strip()
#         cancel_keywords = ['cancel', 'cancle', 'cancellation', 'delete appointment','i want to cancel appointment',]
#         if any(fuzz.ratio(user_input_lower, kw) > 80 or kw in user_input_lower for kw in cancel_keywords):
#             return "cancel"
#         if any(word in user_input_lower for word in ['book', 'appointment', 'doctor', 'schedule','i want to book appointment']):
#             return "book"
#         if re.search(r'(my name is|name is|i am)\s+([A-Za-z\s]+)', user_input_lower):
#             return "name"
#         if any(word in user_input_lower for word in ['pain', 'fever', 'cough', 'anxiety', 'symptom']):
#             return "symptoms"
#         return "greeting"

#     def process_message(self, user_input):
#         user_input = user_input.strip()
#         user_input_lower = user_input.lower()
#         state = st.session_state.conversation_state
#         name = state['patient_data'].get('name', 'friend')
#         intent = self.extract_intent(user_input)

#         if user_input_lower == 'skip':
#             self.reset_conversation()
#             response = f"Conversation reset, {name}. How can I assist you today? 🌟\n1. Booking a new appointment\n2. Canceling an appointment"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response

#         state['last_intent'] = intent

#         try:
#             if intent == "cancel":
#                 return self.handle_cancellation_request()

#             if intent == "name":
#                 match = re.search(r'(my name is|name is|i am)\s+([A-Za-z\s]+)', user_input, re.IGNORECASE)
#                 if match and self.validate_name(match.group(2)):
#                     state['patient_data']['name'] = match.group(2).strip()
#                     name = state['patient_data']['name']
#                     if 'mobile' not in state['patient_data']:
#                         response = f"Thanks, {name}! 😄 Please provide your 10-digit mobile number (e.g., '1234567890')."
#                     else:
#                         response = f"Hi {name}! 😄 How can I assist you? Want to book an appointment or cancel one?"
#                     self.memory.save_context({"input": user_input}, {"output": response})
#                     return response

#             # if intent == "symptoms" and state['step'] == '':
#             #     state['step'] = 'collect_symptoms'
#             #     return self.handle_symptoms(user_input)

#             if intent == "book" or state['step'] == '':
#                 state['step'] = 'collect_patient_info'
#                 response = f"Let's get you an appointment! 😊 Please provide your full name (e.g., 'Kapil Patil')."
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response

#             if state['step'] == 'collect_patient_info':
#                 return self.handle_patient_info(user_input)
#             elif state['step'] == 'collect_mobile':
#                 return self.handle_mobile(user_input)
#             elif state['step'] == 'collect_symptoms':
#                 return self.handle_symptoms(user_input)
#             elif state['step'] == 'collect_duration':
#                 return self.handle_duration(user_input)
#             elif state['step'] == 'collect_history':
#                 return self.handle_medical_history(user_input)
#             elif state['step'] == 'collect_preferences':
#                 return self.handle_preferences(user_input)

#             elif state['step'] == 'slot_selection':
#                 return self.handle_slot_selection(user_input)

#             elif state['step'] == 'confirmation':
#                 return self.handle_confirmation(user_input_lower)

#             else:
#                 response = f"Sorry, {name}, I'm not sure what you mean. 😊 Want to book or cancel an appointment?"
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response
#         except Exception as e:
#             logging.error(f"Error in process_message: {str(e)}")
#             response = f"Oops, something went wrong, {name}: {str(e)}. Click 'Skip' to start over. 😟"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response

#     def handle_symptoms(self, user_input):
#         name = st.session_state.conversation_state['patient_data'].get('name', 'friend')
#         if not user_input.strip():
#             skip_message = self.check_for_skip('input')
#             response = skip_message or f"Please describe your symptoms, {name} (e.g., chest pain, fever). 😊"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response

#         corrected_symptoms = self.correct_symptoms(user_input)
#         if not corrected_symptoms:
#             skip_message = self.check_for_skip('error')
#             response = skip_message or f"Please provide valid symptoms, {name}. Try again! 🙏"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response

#         state = st.session_state.conversation_state
#         state['patient_data']['symptoms'] = corrected_symptoms
#         state['step'] = 'collect_duration'
#         state['error_count']['collect_symptoms'] = 0
#         response = f"Thanks for sharing, {name}. How long have you been experiencing {corrected_symptoms}? (e.g., '2 hours', '3 days', 'none')"
#         self.memory.save_context({"input": user_input}, {"output": response})
#         return response

#     def handle_duration(self, user_input):
#         name = st.session_state.conversation_state['patient_data'].get('name', 'friend')
#         if not user_input.strip():
#             skip_message = self.check_for_skip('collect_duration')
#             response = skip_message or f"Please specify the duration, {name} (e.g., '2 hours', '3 days', 'none'). 😊"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response

#         if not self.validate_duration(user_input):
#             skip_message = self.check_for_skip('collect_duration')
#             response = skip_message or f"Please provide a valid duration, {name} (e.g., '2 hours', '3 days', 'none'). 😊"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response

#         duration = user_input.lower() if user_input.lower() in ['none', 'unknown'] else user_input
#         state = st.session_state.conversation_state
#         state['patient_data']['duration'] = duration
#         state['step'] = 'collect_history'
#         state['error_count']['collect_duration'] = 0
#         response = f"Got it, {name}. Do you have any relevant medical history? (e.g., 'diabetes', 'none')"
#         self.memory.save_context({"input": user_input}, {"output": response})
#         return response

#     def handle_medical_history(self, user_input):
#         name = st.session_state.conversation_state['patient_data'].get('name', 'friend')
#         if not user_input.strip():
#             skip_message = self.check_for_skip('collect_history')
#             response = skip_message or f"Please provide your medical history or type 'none', {name}. 😊"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response

#         state['patient_data']['history'] = user_input.lower() if user_input.lower() == 'none' else user_input
#         state = st.session_state.conversation_state
#         state['step'] = 'collect_preferences'
#         state['error_count']['collect_history'] = 0
#         response = f"Thanks, {name}. Now let's pick your appointment preferences!"
#         self.memory.save_context({"input": user_input}, {"output": response})
#         return response
    
#     def handle_mobile(self, user_input):
#         state = st.session_state.conversation_state
#         name = state['patient_data'].get('name', 'friend')
#         if not user_input.strip():
#             skip_message = self.check_for_skip('collect_mobile')
#             response = skip_message or f"Please provide your 10-digit mobile number, {name} (e.g., '1234567890'). 😊"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response
#         if not self.validate_mobile(user_input):
#             skip_message = self.check_for_skip('collect_mobile')
#             response = skip_message or f"Please provide a valid 10-digit mobile number, {name} (e.g., '1234567890'). 😊"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response
#         state['patient_data']['mobile'] = user_input
#         state['error_count']['collect_mobile'] = 0
#         state['step'] = 'collect_symptoms'
#         response = f"Thanks, {name}! 😊 Please describe your symptoms (e.g., chest pain, fever, anxiety):"
#         self.memory.save_context({"input": user_input}, {"output": response})
#         return response

#     def handle_patient_info(self, user_input):
#         state = st.session_state.conversation_state
#         if 'name' not in state['patient_data']:
#             if not user_input.strip():
#                 skip_message = self.check_for_skip('collect_patient_info_name')
#                 response = skip_message or f"Please provide your full name (e.g., 'Kapil Patil'). 😊"
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response
#             if not self.validate_name(user_input):
#                 skip_message = self.check_for_skip('collect_patient_info_name')
#                 response = skip_message or f"Please provide a valid full name (e.g., 'Kapil Patil'). 😊"
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response
#             state['patient_data']['name'] = user_input.strip()
#             state['error_count']['collect_patient_info_name'] = 0
#             state['step'] = 'collect_mobile'
#             response = f"Thanks, {user_input.strip()}! Now, please provide your 10-digit mobile number (e.g., '1234567890'). 😊"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response
        
 
#         # Collect mobile if not provided
#         if 'mobile' not in state['patient_data']:
#             if not user_input.strip():
#                 skip_message = self.check_for_skip('collect_patient_info_mobile')
#                 response = skip_message or f"Please provide your 10-digit mobile number, {name} (e.g., '1234567890'). 😊"
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response
#             if not self.validate_mobile(user_input):
#                 skip_message = self.check_for_skip('collect_patient_info_mobile')
#                 response = skip_message or f"Please provide a valid 10-digit mobile number, {name} (e.g., '1234567890'). 😊"
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response
#             state['patient_data']['mobile'] = user_input
#             state['error_count']['collect_patient_info_mobile'] = 0

#         # Proceed to triage if name and mobile are present
#         triage_result = self.run_triage()
#         if triage_result:
#             state['step'] = 'collect_preferences'
#             urgency = triage_result.get('urgency', 'Medium (5/10)')
#             suggested_date = self.suggest_date(urgency)
#             response = f"""Thank you, {name}. Here's the triage assessment for your symptoms:

# **Urgency**: {urgency}
# **Recommendation**: {triage_result.get('recommendation', 'Consult a specialist soon.')}
# **Specialization**: {triage_result.get('specialization', 'General Medicine')}
# **Rationale**: {triage_result.get('rationale', 'Based on your symptoms and history.')}
# **Patient Guidance**: {triage_result.get('guidance', 'Monitor symptoms and follow appointment instructions.')}
# **Alert**: {triage_result.get('alert', 'No immediate alerts.')}

# Please select your preferences below to find an appointment! 🌟"""
#             state['triage_message'] = response
#             if "High" in urgency:
#                 st.warning(f"⚠️ Urgent: {triage_result.get('guidance', 'Call 911 if symptoms worsen.')}")
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response
#         skip_message = self.check_for_skip('collect_patient_info_mobile')
#         response = skip_message or f"Sorry, I couldn't analyze your symptoms, {name}. Try again or click 'Skip'. 🙏"
#         self.memory.save_context({"input": user_input}, {"output": response})
#         return response

#     def run_triage(self):
#         try:
#             triage_input = {
#                 "symptoms": st.session_state.conversation_state['patient_data']['symptoms'],
#                 "duration": st.session_state.conversation_state['patient_data'].get('duration'),
#                 "history": st.session_state.conversation_state['patient_data'].get('history')
#             }
#             triage_result = self.triage_agent.invoke(json.dumps(triage_input))
#             triage_result = {
#                 'urgency': triage_result.get('urgency', 'Medium (5/10)'),
#                 'recommendation': triage_result.get('recommendation', 'Consult a specialist.'),
#                 'specialization': triage_result.get('specialization', 'General Medicine'),
#                 'rationale': triage_result.get('rationale', f"Symptoms: {triage_input['symptoms']} for {triage_input['duration']}."),
#                 'guidance': triage_result.get('guidance', 'Monitor symptoms.'),
#                 'alert': triage_result.get('alert', 'No alerts.')
#             }
#             st.session_state.conversation_state['triage_result'] = triage_result
#             return triage_result
#         except Exception as e:
#             logging.error(f"Triage error: {str(e)}")
#             return None

#     def handle_preferences(self, preferences):
#         name = st.session_state.conversation_state['patient_data'].get('name', 'friend')
#         if isinstance(preferences, str):
#             if preferences.lower() == 'any':
#                 preferences_input = ['any'] * 6
#             else:
#                 preferences_input = [pref.strip() for pref in preferences.split(',')]
#                 preferences_input += ['any'] * (6 - len(preferences_input))
#         else:
#             preferences_input = preferences

#         date_pref = None
#         time_pref = None
#         gender_pref = "Any"
#         location_pref = "Any"
#         type_pref = "Any"
#         insurance_pref = "Any"

#         if preferences_input[0].lower() != 'any':
#             validated_date = self.validate_date(preferences_input[0])
#             if not validated_date:
#                 skip_message = self.check_for_skip('collect_preferences')
#                 response = skip_message or f"Invalid date, {name}. Use DD-MM-YYYY (e.g., '{self.suggest_date(st.session_state.conversation_state['triage_result'].get('urgency', ''))}'). 😊"
#                 self.memory.save_context({"input": str(preferences_input)}, {"output": response})
#                 return response
#             date_pref = validated_date

#         if preferences_input[1].lower() != 'any':
#             if not self.validate_time(preferences_input[1]):
#                 skip_message = self.check_for_skip('collect_preferences')
#                 response = skip_message or f"Invalid time, {name}. Use HH:MM (e.g., '14:30') or 'any'. 😊"
#                 self.memory.save_context({"input": str(preferences_input)}, {"output": response})
#                 return response
#             time_pref = preferences_input[1]

#         if preferences_input[2].lower() != 'any':
#             if preferences_input[2].title() not in self.gender_options:
#                 skip_message = self.check_for_skip('collect_preferences')
#                 response = skip_message or f"Invalid gender, {name}. Choose from {', '.join(self.gender_options)}. 😊"
#                 self.memory.save_context({"input": str(preferences_input)}, {"output": response})
#                 return response
#             gender_pref = preferences_input[2].title()

#         if preferences_input[3].lower() != 'any':
#             locations = self.get_locations()
#             if preferences_input[3].title() not in locations:
#                 skip_message = self.check_for_skip('collect_preferences')
#                 response = skip_message or f"Invalid location, {name}. Choose from {', '.join(locations)}. 😊"
#                 self.memory.save_context({"input": str(preferences_input)}, {"output": response})
#                 return response
#             location_pref = preferences_input[3].title()

#         if preferences_input[4].lower() != 'any':
#             if preferences_input[4].title() not in self.appointment_types:
#                 skip_message = self.check_for_skip('collect_preferences')
#                 response = skip_message or f"Invalid appointment type, {name}. Choose from {', '.join(self.appointment_types)}. 😊"
#                 self.memory.save_context({"input": str(preferences_input)}, {"output": response})
#                 return response
#             type_pref = preferences_input[4].title()

#         if preferences_input[5].lower() != 'any':
#             if preferences_input[5].title() not in self.insurance_options:
#                 skip_message = self.check_for_skip('collect_preferences')
#                 response = skip_message or f"Invalid insurance, {name}. Choose from {', '.join(self.insurance_options)}. 😊"
#                 self.memory.save_context({"input": str(preferences_input)}, {"output": response})
#                 return response
#             insurance_pref = preferences_input[5].title()

#         st.session_state.conversation_state['patient_data'].update({
#             'date': date_pref,
#             'preferred_time': time_pref,
#             'gender': gender_pref,
#             'location': location_pref,
#             'appointment_type': type_pref,
#             'insurance': insurance_pref
#         })

#         scheduling_result = self.run_scheduling()
#         if scheduling_result:
#             st.session_state.conversation_state['step'] = 'slot_selection'
#             st.session_state.conversation_state['error_count']['collect_preferences'] = 0
#             response = self.format_available_slots(scheduling_result)
#             self.memory.save_context({"input": str(preferences_input)}, {"output": response})
#             return response
#         skip_message = self.check_for_skip('collect_preferences')
#         response = skip_message or f"No slots found, {name}. Try different preferences or 'any'. 😊"
#         self.memory.save_context({"input": str(preferences_input)}, {"output": response})
#         return response

#     def run_scheduling(self):
#         try:
#             triage_result = st.session_state.conversation_state.get('triage_result')
#             patient_data = st.session_state.conversation_state['patient_data']
#             scheduling_input = {
#                 "specialization": triage_result.get('specialization', 'Any'),
#                 "date": patient_data.get('date'),
#                 "is_telehealth": None if patient_data.get('appointment_type') == 'Any' else (patient_data.get('appointment_type') == 'Telehealth'),
#                 "gender": patient_data.get('gender', 'Any'),
#                 "location": None if patient_data.get('location') == 'Any' else patient_data.get('location'),
#                 "is_insurance": None if patient_data.get('insurance') == 'Any' else (patient_data.get('insurance') == 'Yes'),
#                 "urgency": triage_result.get('urgency', 'Medium (5/10)')
#             }
#             scheduling_result = self.scheduling_agent.invoke(
#                 json.dumps(scheduling_input),
#                 preferred_time=patient_data.get('preferred_time', None)
#             )
#             if isinstance(scheduling_result, list):
#                 scheduling_result = sorted(
#                     scheduling_result,
#                     key=lambda x: (
#                         datetime.strptime(x.get('appointment', '').split(' on ')[1], '%Y-%m-%d') if ' on ' in x.get('appointment', '') else datetime.max,
#                         x.get('time', '23:59')
#                     )
#                 )[:3]
#             st.session_state.conversation_state['scheduling_result'] = scheduling_result
#             return scheduling_result
#         except Exception as e:
#             logging.error(f"Scheduling error: {str(e)}")
#             return None

#     def format_available_slots(self, slots):
#         name = st.session_state.conversation_state['patient_data'].get('name', 'friend')
#         if not slots or isinstance(slots, dict) and "error" in slots:
#             response = f"No available slots found, {name}. Try different preferences or select 'any'. 😊"
#             st.session_state.conversation_state['step'] = 'collect_preferences'
#             return response + "\n\nPlease select different preferences below to try again. 😊"

#         response = f"Here are the top 3 available slots, {name}:\n\n"
#         for i, slot in enumerate(slots, 1):
#             appointment = slot.get('appointment', '')
#             location = slot.get('location', '')
#             appointment_type = slot.get('type', '')
#             time = slot.get('time', 'Not specified')
#             slot_id = slot.get('slot_id')
#             response += f"**Option {i} (Slot ID: {slot_id})**:\n"
#             response += f"- {appointment}\n"
#             response += f"- Location: {location}\n"
#             if appointment_type:
#                 response += f"- Type: {appointment_type}\n"
#             response += f"- Time: {time}\n\n"
#         response += f"Which slot would you like to confirm, {name}? Please select an option below:"
#         return response

#     def handle_slot_selection(self, user_input):
#         name = st.session_state.conversation_state['patient_data'].get('name', 'friend')
#         try:
#             slot_number = int(user_input.strip()) - 1
#             scheduling_result = st.session_state.conversation_state['scheduling_result']
#             if 0 <= slot_number < len(scheduling_result):
#                 selected_slot = scheduling_result[slot_number]
#                 st.session_state.conversation_state['selected_slot'] = selected_slot
#                 st.session_state.conversation_state['step'] = 'confirmation'
#                 st.session_state.conversation_state['error_count']['slot_selection'] = 0
#                 appointment = selected_slot.get('appointment', '')
#                 location = selected_slot.get('location', '')
#                 appointment_type = selected_slot.get('type', '')
#                 slot_id = selected_slot.get('slot_id')
#                 instructions = selected_slot.get('instructions', 'Arrive 15 minutes early.')
#                 response = f"""Awesome pick, {name}! You've selected:

# **Appointment**: {appointment} (30-minute consultation)
# **Location**: {location}
# **Type**: {appointment_type or 'Not specified'}
# **Slot ID**: {slot_id}
# **Instructions**: {instructions}

# Please confirm by clicking 'Confirm' or 'Cancel' to go back."""
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response
#             skip_message = self.check_for_skip('slot_selection')
#             response = skip_message or f"Please select a valid option, {name}. 😊"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response
#         except ValueError:
#             skip_message = self.check_for_skip('slot_selection')
#             response = skip_message or f"Please enter a number, {name} (e.g., '1'). 😊"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response

#     def handle_confirmation(self, user_input):
#         name = st.session_state.conversation_state['patient_data'].get('name', 'friend')
#         if user_input.lower() in ['yes', 'y', 'confirm', 'ok']:
#             return self.confirm_appointment()
#         elif user_input.lower() in ['no', 'n', 'cancel']:
#             self.save_incomplete_appointment()  # <-- Add this line
#             self.reset_conversation()
#             response = f"No worries, {name}, I've cancelled the booking. Can I help with anything else? 😊"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response
#         skip_message = self.check_for_skip('confirmation')
#         response = skip_message or f"Please select 'Confirm' or 'Cancel', {name}. 😊"
#         self.memory.save_context({"input": user_input}, {"output": response})
#         return response

#     def confirm_appointment(self):
#         name = st.session_state.conversation_state['patient_data'].get('name', 'patient')
#         try:
#             selected_slot = st.session_state.conversation_state['selected_slot']
#             patient_data = st.session_state.conversation_state['patient_data']
#             slot_id = selected_slot.get('slot_id')
#             logging.info(f"Confirming appointment for slot: {slot_id}, selected_slot: {selected_slot}")

#             # Check if slot_id already exists in appointments
#             conn = self.get_db_connection()
#             if not conn:
#                 logging.error("Failed to connect to database for appointment check")
#                 response = f"Booking error, {name}: Unable to verify slot. 😟 Try again or click 'Skip'."
#                 self.memory.save_context({"input": "confirm"}, {"output": response})
#                 return response
#             try:
#                 with conn.cursor() as cur:
#                     cur.execute("SELECT patient_id FROM appointments WHERE slot_id = %s", (slot_id,))
#                     existing_appointment = cur.fetchone()
#                 if existing_appointment:
#                     logging.warning(f"Slot {slot_id} already booked")
#                     response = f"Booking error, {name}: Slot {slot_id} is already booked. 😟 Please select another slot or click 'Skip'."
#                     self.memory.save_context({"input": "confirm"}, {"output": response})
#                     return response
#             except Exception as e:
#                 logging.error(f"Error checking existing appointment: {str(e)}")
#                 response = f"Booking error, {name}: Unable to verify slot. 😟 Try again or click 'Skip'."
#                 self.memory.save_context({"input": "confirm"}, {"output": response})
#                 return response
#             finally:
#                 conn.close()

#             # Validate slot availability
#             if not self.check_slot_status(slot_id):
#                 response = f"Booking error, {name}: Slot {slot_id} is not available. 😟 Try again or click 'Skip'."
#                 self.memory.save_context({"input": "confirm"}, {"output": response})
#                 return response

#             # Extract date and time from slot
#             date_str = selected_slot.get('date', '')
#             time_str = selected_slot.get('time', '')
#             if not date_str or not time_str:
#                 logging.error(f"Missing date or time in selected_slot: {selected_slot}")
#                 response = f"Booking error, {name}: Invalid slot details. 😟 Try again or click 'Skip'."
#                 self.memory.save_context({"input": "confirm"}, {"output": response})
#                 return response

#             # Validate time format
#             try:
#                 if time_str.lower() != 'any':
#                     if re.match(r'^\d{2}:\d{2}$', time_str):
#                         time_formatted = time_str
#                     else:
#                         time_obj = datetime.strptime(time_str, '%I:%M %p')
#                         time_formatted = time_obj.strftime('%H:%M')
#                 else:
#                     time_formatted = '09:00'  # Default time if 'any'
#             except ValueError as e:
#                 logging.error(f"Invalid time format: {time_str}. Error: {str(e)}")
#                 response = f"Booking error, {name}: Invalid time format: {time_str}. Expected HH:MM. 😟 Try again or click 'Skip'."
#                 self.memory.save_context({"input": "confirm"}, {"output": response})
#                 return response

#             appointment_details = {
#                 "patient_id": str(uuid.uuid4()),
#                 "dr_id": selected_slot.get('dr_id', 'Unknown'),
#                 "branch_id": selected_slot.get('branch_id', 'Unknown'),
#                 "patient_name": patient_data.get('name', 'Unknown'),
#                 "patient_mobile_number": patient_data.get('mobile', 'Unknown'),
#                 "date": date_str,
#                 "time": time_formatted,
#                 "symptoms": patient_data.get('symptoms', 'Not specified'),
#                 "slot_id": slot_id
#             }

#             # Validate appointment details
#             if not all([appointment_details[key] != 'Unknown' for key in ['dr_id', 'branch_id', 'patient_name', 'patient_mobile_number']]):
#                 logging.error(f"Invalid appointment details: {appointment_details}")
#                 response = f"Booking error, {name}: Missing required information. 😟 Try again or click 'Skip'."
#                 self.memory.save_context({"input": "confirm"}, {"output": response})
#                 return response

#             # Invoke appointment manager
#             try:
#                 appointment_result = appointment_manager(json.dumps(appointment_details))
#                 if isinstance(appointment_result, dict) and "error" in appointment_result:
#                     logging.error(f"Appointment manager error: {appointment_result['error']}")
#                     response = f"Booking error, {name}: {appointment_result['error']}. 😟 Try again or click 'Skip'."
#                     self.memory.save_context({"input": "confirm"}, {"output": response})
#                     return response
#             except Exception as e:
#                 logging.error(f"Appointment manager invocation failed: {str(e)}")
#                 response = f"Booking error, {name}: {str(e)}. 😟 Try again or click 'Skip'."
#                 self.memory.save_context({"input": "confirm"}, {"output": response})
#                 return response

#             # Insert into appointments table
#             if not self.insert_appointment(appointment_details):
#                 response = f"Booking error, {name}: Failed to record appointment in database. 😟 Try again later."
#                 self.memory.save_context({"input": "confirm"}, {"output": response})
#                 return response

#             # Send notification
#             notification_result = {}
#             try:
#                 notification_result = self.notification_agent.invoke(json.dumps(selected_slot))
#                 st.session_state.conversation_state['notification_result'] = notification_result
#             except Exception as e:
#                 logging.error(f"Notification error: {str(e)}")
#                 notification_result = {'sms_message': 'Failed to send SMS', 'email_message': 'Failed to send email'}

#             location = selected_slot.get('location', '')
#             appointment_type = selected_slot.get('type', '')
#             instructions = selected_slot.get('instructions', 'Arrive 15 minutes early.')
#             if selected_slot.get('is_insurance', False):
#                 instructions += " Please bring your insurance card."

#             ehr = f"EHR updated: {name} booked for {selected_slot.get('appointment', '')}."
#             reminder = f"SMS reminder scheduled for {name} at 6 PM today."

#             # Display success message with details in a formatted box
#             success_message = f"""🎉 Appointment Successfully Confirmed!

# **Patient Name**: {name}
# **Appointment**: {selected_slot.get('appointment', '')}
# **Location**: {location}
# **Type**: {appointment_type or 'Not specified'}
# **Date**: {date_str}
# **Time**: {time_formatted}
# **Slot ID**: {slot_id}
# **Symptoms**: {patient_data.get('symptoms', 'Not specified')}
# **Instructions**: {instructions}
# **Notifications**:
# - SMS: {notification_result.get('sms_message', 'Sent')}
# - Email: {notification_result.get('email_message', 'Sent')}
# - Reminder: {reminder}
# **System Updates**: {ehr}

# You're all set, {name}! 😄 Need help with anything else?"""
#             st.success(success_message)
#             self.memory.save_context({"input": "confirm"}, {"output": success_message})
            

#             # Clear chat history and reset conversation
#             st.session_state.conversation_state['chat_history'].clear()
#             self.reset_conversation()
#             return success_message

#         except Exception as e:
#             logging.error(f"Error confirming appointment: {str(e)}")
#             response = f"Sorry, {name}, something went wrong: {str(e)}. 🙏 Click 'Skip' to start over."
#             self.memory.save_context({"input": "confirm"}, {"output": response})
#             return response

#     def handle_cancellation_request(self):
#         name = st.session_state.conversation_state['patient_data'].get('name', '')
#         st.session_state.conversation_state['step'] = 'cancellation'
#         response = f"Let's cancel your appointment, {name}. 😊 Please provide your slot ID (e.g., 'SLOT454945'):"
#         self.memory.save_context({"input": "cancel"}, {"output": response})
#         return response

#     def handle_cancellation(self, user_input):
#         name = st.session_state.conversation_state['patient_data'].get('name', 'friend')
#         try:
#             slot_id = user_input.strip()
#             if not slot_id:
#                 skip_message = self.check_for_skip('cancellation')
#                 response = skip_message or f"Please provide a valid slot ID, {name}. 😊"
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response

#             # Check if slot_id exists in appointments
#             conn = self.get_db_connection()
#             if not conn:
#                 logging.error("Failed to connect to database for appointment check")
#                 response = f"Error checking appointment, {name}. 😟 Try again later."
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response
#             try:
#                 with conn.cursor() as cur:
#                     cur.execute(
#                         """
#                         SELECT patient_id, branch_id, patient_name, patient_mobile_number, date, time, symptoms
#                         FROM appointments
#                         WHERE slot_id = %s
#                         """,
#                         (slot_id,)
#                     )
#                     appointment = cur.fetchone()
#                 conn.close()
#                 if not appointment:
#                     skip_message = self.check_for_skip('cancellation')
#                     response = skip_message or f"No appointment found for slot {slot_id}, {name}. 😊 Please check the slot ID."
#                     self.memory.save_context({"input": user_input}, {"output": response})
#                     return response

#                 # Appointment found, prepare details
#                 appointment_details = {
#                     'patient_id': appointment[0],
#                     'branch_id': appointment[1],
#                     'patient_name': appointment[2],
#                     'patient_mobile_number': appointment[3],
#                     'date': appointment[4],
#                     'time': appointment[5],
#                     'symptoms': appointment[6]
#                 }
#             except Exception as e:
#                 logging.error(f"Error querying appointments: {str(e)}")
#                 response = f"Error checking appointment, {name}: {str(e)}. 😟 Try again later."
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response

#             # Proceed with cancellation
#             cancellation_details = {"slot_id": slot_id}
#             try:
#                 cancellation_result = cancellation_manager_by_slot(json.dumps(cancellation_details))
#                 if isinstance(cancellation_result, dict) and "error" in cancellation_result:
#                     logging.error(f"Cancellation error: {cancellation_result['error']}")
#                     skip_message = self.check_for_skip('cancellation')
#                     response = skip_message or f"Error cancelling, {name}: {cancellation_result['error']}. 😟"
#                     self.memory.save_context({"input": user_input}, {"output": response})
#                     return response
#             except Exception as e:
#                 logging.error(f"Cancellation manager invocation failed: {str(e)}")
#                 response = f"Error cancelling, {name}: {str(e)}. 😟 Try again later."
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response

#             # Insert cancellation record
#             if not self.insert_cancellation(slot_id, appointment_details):
#                 response = f"Error recording cancellation, {name}. 😟 Try again later."
#                 self.memory.save_context({"input": user_input}, {"output": response})
#                 return response

#             # Display success message with details in a formatted box
#             success_message = f"""🎉 Appointment Successfully Cancelled!

# **Patient Name**: {appointment_details.get('patient_name', name)}
# **Slot ID**: {slot_id}
# **Date**: {appointment_details.get('date', 'N/A')}
# **Time**: {appointment_details.get('time', 'N/A')}
# **Symptoms**: {appointment_details.get('symptoms', 'N/A')}
# **Branch**: {appointment_details.get('branch_id', 'N/A')}
# **Cancellation Time**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
# **Status**: Cancelled

# Need help booking a new appointment or something else? 😄"""
#             st.success(success_message)
#             self.memory.save_context({"input": user_input}, {"output": success_message})

#             # Clear chat history and reset conversation
#             st.session_state.conversation_state['chat_history'].clear()
#             self.reset_conversation()
#             return success_message
#         except Exception as e:
#             logging.error(f"Error cancelling appointment: {str(e)}")
#             skip_message = self.check_for_skip('cancellation')
#             response = skip_message or f"Error cancelling, {name}: {str(e)}. 😟"
#             self.memory.save_context({"input": user_input}, {"output": response})
#             return response

#     def reset_conversation(self):
#         st.session_state.conversation_state = {
#             'step': '',
#             'patient_data': {},
#             'triage_result': None,
#             'scheduling_result': None,
#             'selected_slot': None,
#             'appointment_result': None,
#             'notification_result': None,
#             'error_count': {},
#             'chat_history': [],
#             'triage_message': None,
#             'last_intent': None
#         }
#         self.memory.clear()

# def main():
#     st.set_page_config(page_title="HealthConnect - Intelligent Appointment System", page_icon="🏥", layout="wide")
#     logging.info("Rendering main UI")
#     st.title("HealthConnect - Your Smart Healthcare Assistant")
#     st.markdown("Hey there! I'm HealthConnect, ready to make your doctor appointments a breeze. Let’s dive in! 😄")

#     if 'conversation_state' not in st.session_state:
#         st.session_state.conversation_state = {
#             'step': '',
#             'patient_data': {},
#             'triage_result': None,
#             'scheduling_result': [],
#             'selected_slot': None,
#             'appointment_result': None,
#             'notification_result': None,
#             'error_count': {},
#             'chat_history': [],
#             'triage_message': None,
#             'last_intent': None
#         }

#     st.markdown("""
#     <style>
#         .user-message {
#             background-color: #1976d2;
#             color: white;
#             border-radius: 10px;
#             padding: 10px;
#             margin: 10px 0;
#             max-width: 70%;
#             float: right;
#             clear: both;
#         }
#         .bot-message {
#             background-color: #f5f5f5;
#             color: #333;
#             border-radius: 10px;
#             padding: 10px;
#             margin: 10px 0;
#             max-width: 70%;
#             float: left;
#             clear: both;
#         }
#         .stButton>button {
#             background-color: #4CAF50;
#             color: white;
#             border-radius: 5px;
#             margin-right: 5px;
#         }
#         .success-box {
#             border: 2px solid #4CAF50;
#             background-color: #e8f5e9;
#             padding: 15px;
#             border-radius: 10px;
#             margin: 10px 0;
#         }
#     </style>
#     """, unsafe_allow_html=True)
#     logging.info("CSS applied")

#     chatbot = HealthcareChatbot()
#     state = st.session_state.conversation_state

#     # Top bar for Quit button
#     with st.container():
#         st.button("Quit", on_click=lambda: (
#             state['chat_history'].append(("bot", "Thanks for visiting HealthConnect! 😊 Take care!")),
#             chatbot.reset_conversation(),
#             st.rerun()
#         ))

#     # Main content area
#     with st.container():
#         # Triage message
#         with st.container():
#             if state['triage_message']:
#                 st.markdown(f'<div class="bot-message">HealthConnect: {state["triage_message"]}</div>', unsafe_allow_html=True)

#         # Preferences form
#         with st.container():
#             if state['step'] == 'collect_preferences':
#                 logging.info("Rendering preferences form")
#                 st.subheader("Pick Your Appointment Details")
#                 with st.form(key="preferences_form", clear_on_submit=True):
#                     suggested_date = chatbot.suggest_date(state['triage_result'].get('urgency', ''))
#                     date_obj = datetime.strptime(suggested_date, "%d-%m-%Y")
#                     date = st.date_input("Preferred Date", value=date_obj, min_value=datetime.now().date())
#                     time = st.text_input("Preferred Time (HH:MM or 'any')", value="any")
#                     gender = st.selectbox("Doctor Gender", options=chatbot.gender_options)
#                     location = st.selectbox("Location", options=chatbot.get_locations())
#                     appointment_type = st.selectbox("Appointment Type", options=chatbot.appointment_types)
#                     insurance = st.selectbox("Insurance", options=chatbot.insurance_options)
#                     submit_prefs = st.form_submit_button("Find Slots")
#                     if submit_prefs:
#                         date_str = date.strftime("%d-%m-%Y") if date else ""
#                         logging.info(f"Preferences: {date_str}, {time}, {gender}, {location}, {appointment_type}, {insurance}")
#                         prefs_input = [date_str, time, gender, location, appointment_type, insurance]
#                         try:
#                             with st.spinner("Searching for slots..."):
#                                 response = chatbot.handle_preferences(prefs_input)
#                             state['chat_history'].append(("user", f"{date_str}, {time}, {gender}, {location}, {appointment_type}, {insurance}"))
#                             state['chat_history'].append(("bot", response))
#                             state['triage_message'] = None
#                             st.rerun()
#                         except Exception as e:
#                             logging.error(f"Error handling preferences: {str(e)}")
#                             st.error(f"Oops! Something went wrong: {str(e)}.")

#         # Chat history and input
#         with st.container():
#             logging.info("Rendering chat history and input form")
#             for sender, message in state['chat_history']:
#                 st.markdown(f'<div class="{sender}-message">{message}</div>', unsafe_allow_html=True)

#             # Input form
#             with st.form(key="user_input_form", clear_on_submit=True):
#                 user_input = st.text_input("Chat with HealthConnect", placeholder="E.g., 'I need to cancel' or 'Book an appointment'")
#                 col1, col2 = st.columns(2)
#                 submit_clicked = col1.form_submit_button("Submit")
#                 skip_clicked = col2.form_submit_button("Skip")

#                 if submit_clicked and user_input:
#                     logging.info(f"User input: {user_input}")
#                     try:
#                         with st.spinner("Processing..."):
#                             st.progress(0.3, text="Understanding your request...")
#                             import time
#                             time.sleep(0.5)
#                             st.progress(1.0, text="Done!")
#                             if state['step'] == 'cancellation':
#                                 response = chatbot.handle_cancellation(user_input)
#                             else:
#                                 response = chatbot.process_message(user_input)
#                             state['chat_history'].append(("user", user_input))
#                             state['chat_history'].append(("bot", response))
#                             state['triage_message'] = None
#                             st.rerun()
#                     except Exception as e:
#                         logging.error(f"Error processing input: {e}")
#                         st.error(f"Sorry, error: {e}. Click 'Skip' to try again.")

#         # Slot selection
#         with st.container():
#             if state['step'] == 'slot_selection' and 'scheduling_result' in state:
#                 logging.info("Rendering slot selection")
#                 st.subheader("Choose Your Slot")
#                 for i, slot in enumerate(state['scheduling_result'], 1):
#                     slot_label = f"Slot {i}: {slot.get('appointment', '')}, {slot.get('location', '')}, {slot.get('type', '')}, {slot.get('time', 'Not specified')}"
#                     if st.button(slot_label, key=f"slot_{i}"):
#                         logging.info(f"Slot {i} selected")
#                         try:
#                             with st.spinner("Processing slot..."):
#                                 response = chatbot.handle_slot_selection(str(i))
#                             state['chat_history'].append(("user", f"Slot {i}"))
#                             state['chat_history'].append(("bot", response))
#                             st.rerun()
#                         except Exception as e:
#                             logging.error(f"Error processing slot: {e}")
#                             st.error(f"Error selecting slot: {e}. Try again.")

#         # Confirmation buttons
#         with st.container():
#             if state['step'] == 'confirmation':
#                 logging.info("Rendering confirmation")
#                 st.subheader("Confirm Your Appointment")
#                 col1, col2 = st.columns(2)
#                 with col1:
#                     if st.button("Confirm"):
#                         logging.info("Confirm button clicked")
#                         try:
#                             with st.spinner("Confirming appointment..."):
#                                 response = chatbot.handle_confirmation("yes")
#                             state['chat_history'].append(("user", "Confirm"))
#                             state['chat_history'].append(("bot", response))
#                             st.rerun()
#                         except Exception as e:
#                             logging.error(f"Error confirming booking: {e}")
#                             st.error(f"Sorry, error: {e}")
#                 with col2:
#                     if st.button("Cancel"):
#                         logging.info("Cancel button clicked")
#                         try:
#                             with st.spinner("Canceling selection..."):
#                                 response = chatbot.handle_confirmation("no")
#                             state['chat_history'].append(("user", "Cancel"))
#                             state['chat_history'].append(("bot", response))
#                             st.rerun()
#                         except Exception as e:
#                             logging.error(f"Error canceling selection: {e}")
#                             st.error(f"Sorry, error: {e}")

# if __name__ == "__main__":
#     main()


import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import difflib
import json
from datetime import datetime, timedelta
import pandas as pd
import re
import psycopg2
from dotenv import load_dotenv
import logging
import streamlit as st
from langchain.prompts import ChatPromptTemplate
from langchain.memory import ConversationBufferMemory
from langchain.schema import HumanMessage, SystemMessage
from fuzzywuzzy import fuzz
import uuid
from app.agents.triage_agent import create_triage_agent
from app.agents.scheduling_agent import create_scheduling_agent
from app.agents.notification_agent import create_notification_agent
from app.tools.appointment_manager import appointment_manager
from app.tools.cancellation_manager import cancellation_manager_by_slot
from app.config.llm_config import llm

load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class HealthcareChatbot:
    def __init__(self):
        self.triage_agent = create_triage_agent()
        self.scheduling_agent = create_scheduling_agent()
        self.notification_agent = create_notification_agent()
        self.time_options = ["any"]
        self.appointment_types = ["Any", "In-person", "Telehealth"]
        self.gender_options = ["Any", "Male", "Female"]
        self.insurance_options = ["Any", "Yes", "No"]
        self.max_errors = 3
        self.symptom_suggestions = [
                # General
                "fever", "chills", "fatigue", "weakness", "night sweats", "weight loss", "weight gain",
                "loss of appetite", "malaise", "swelling",

                # Pain (by location)
                "chest pain", "abdominal pain", "back pain", "headache", "joint pain", "muscle pain",
                "knee pain", "hip pain", "shoulder pain", "ankle pain", "neck pain", "pelvic pain",

                # Respiratory
                "cough", "shortness of breath", "wheezing", "chest tightness", "nasal congestion",
                "runny nose", "sore throat", "hoarseness", "difficulty breathing", "postnasal drip",

                # Cardiovascular
                "palpitations", "fainting", "leg swelling", "bluish lips or fingers",

                # Gastrointestinal
                "nausea", "vomiting", "diarrhea", "constipation", "bloating", "indigestion",
                "heartburn", "blood in stool", "abdominal cramping", "difficulty swallowing",
                "loss of bowel control",

                # Neurological
                "dizziness", "vertigo", "tingling", "numbness", "memory loss", "confusion",
                "slurred speech", "seizures", "loss of balance", "tremors", "blurred vision",
                "difficulty concentrating",

                # Dermatological
                "skin rash", "itching", "dry skin", "hives", "acne", "bruising", "hair loss",
                "nail changes", "scalp irritation",

                # Psychological
                "anxiety", "depression", "insomnia", "irritability", "mood swings", "hallucinations",
                "panic attacks", "suicidal thoughts",

                # Genitourinary
                "burning urination", "frequent urination", "blood in urine", "urinary incontinence",
                "painful urination", "pelvic pressure",

                # Eyes, Ears, Mouth
                "eye redness", "eye discharge", "double vision", "vision loss", "hearing loss",
                "ear pain", "tinnitus", "toothache", "bleeding gums", "mouth ulcers",

                # Others
                "loss of smell", "loss of taste", "excessive thirst", "excessive sweating",
                "cold hands and feet", "lumps or masses", "enlarged lymph nodes"
            ]


        # LangChain setup
        self.memory = ConversationBufferMemory(return_messages=True)
        self.prompt_template = ChatPromptTemplate.from_messages([
            SystemMessage(content="""You are HealthConnect, an AI for doctor appointment scheduling. 
            - Use a professional, warm tone with emojis (😊, 🌟, ⚠️).
            - Personalize with user's name.
            - Classify intent (book, cancel, name, symptoms) with fuzzy matching for misspellings.
            - For booking: Collect name, mobile, symptoms, duration, history, preferences, then triage and schedule.
            - For cancellation: Prompt for slot ID and process.
            - Provide structured triage and booking outputs.
            - Reset history after confirmation.
            - Handle errors with 'Click Skip to start over' messages."""),
            ("human", "{history}"),
            ("human", "Current input: {input}\nUser data: {user_data}\nTriage result: {triage_result}\nScheduling result: {scheduling_result}")
        ])

    def get_db_connection(self):
        try:
            return psycopg2.connect(
                user=os.getenv('DB_USER'),
                password=os.getenv('DB_PASSWORD'),
                host=os.getenv('DB_HOST'),
                port=os.getenv('DB_PORT'),
                database=os.getenv('DB_NAME')
            )
        except Exception as e:
            logging.error(f"Database connection error: {str(e)}")
            return None

    def check_slot_status(self, slot_id):
        conn = self.get_db_connection()
        if not conn:
            logging.error("Failed to connect to database for slot status check")
            return False
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT status FROM slots WHERE slot_id = %s", (slot_id,))
                result = cur.fetchone()
                if result and result[0] == 'Available':
                    return True
                logging.warning(f"Slot {slot_id} is not available or does not exist")
                return False
        except Exception as e:
            logging.error(f"Error checking slot status: {str(e)}")
            return False
        finally:
            conn.close()

    def insert_appointment(self, appointment_details):
        logging.info(f"insert_appointment called for slot {appointment_details['slot_id']}")

        conn = self.get_db_connection()
        if not conn:
            logging.error("Failed to connect to database for appointment insertion")
            return False
        try:
            with conn.cursor() as cur:
                # Check if slot_id already exists
                cur.execute("SELECT slot_id FROM appointments WHERE slot_id = %s", (appointment_details['slot_id'],))
                if cur.fetchone():
                    logging.error(f"Slot {appointment_details['slot_id']} already booked")
                    return False
                # Insert appointment
                cur.execute(
                    """
                    INSERT INTO appointments (patient_id, dr_id, branch_id, patient_name, patient_mobile_number, date, time, symptoms, slot_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        appointment_details['patient_id'],
                        appointment_details['dr_id'],
                        appointment_details['branch_id'],
                        appointment_details['patient_name'],
                        appointment_details['patient_mobile_number'],
                        appointment_details['date'],
                        appointment_details['time'],
                        appointment_details['symptoms'],
                        appointment_details['slot_id']
                    )
                )
                # Update slot status
                cur.execute("UPDATE slots SET status = 'Booked' WHERE slot_id = %s", (appointment_details['slot_id'],))
                conn.commit()
            logging.info(f"Appointment inserted for {appointment_details['patient_name']}, slot {appointment_details['slot_id']}")
            return True
        except Exception as e:
            logging.error(f"Error inserting appointment: {str(e)}")
            return False
        finally:
            conn.close()

    def insert_cancellation(self, slot_id, appointment_details):
        conn = self.get_db_connection()
        if not conn:
            logging.error("Failed to connect to database for cancellation")
            return False
        try:
            with conn.cursor() as cur:
                # Insert cancellation record
                cur.execute(
                    """
                    INSERT INTO cancelled_appointments (patient_id, branch_id, patient_name, patient_mobile_number, date, time, symptoms, cancellation_time)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        appointment_details['patient_id'],
                        appointment_details['branch_id'],
                        appointment_details['patient_name'],
                        appointment_details['patient_mobile_number'],
                        appointment_details['date'],
                        appointment_details['time'],
                        appointment_details['symptoms'],
                        datetime.now()
                    )
                )
                # Delete from appointments
                cur.execute("DELETE FROM appointments WHERE slot_id = %s", (slot_id,))
                # Update slot status
                cur.execute("UPDATE slots SET status = 'Available' WHERE slot_id = %s", (slot_id,))
                conn.commit()
            logging.info(f"Cancellation recorded for {appointment_details['patient_name']}, slot {slot_id}")
            return True
        except Exception as e:
            logging.error(f"Error inserting cancellation: {str(e)}")
            return False
        finally:
            conn.close()

    def save_incomplete_appointment(self):
        state = st.session_state.conversation_state
        patient_data = state.get('patient_data', {})
        if not patient_data:
            return
        try:
            conn = self.get_db_connection()
            if not conn:
                logging.error("Failed to connect to DB for incomplete appointment")
                return
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO incomplete_appointments (patient_name, patient_mobile, symptoms, duration, history)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        patient_data.get('name', ''),
                        patient_data.get('mobile', ''),
                        patient_data.get('symptoms', ''),
                        patient_data.get('duration', ''),
                        patient_data.get('history', '')
                    )
                )
                conn.commit()
            logging.info(f"Incomplete appointment saved for {patient_data.get('name', '')}")
        except Exception as e:
            logging.error(f"Error saving incomplete appointment: {str(e)}")
        finally:
            if 'conn' in locals():
                conn.close()

    def get_locations(self):
        conn = self.get_db_connection()
        if not conn:
            return ["Any"]
        try:
            with conn.cursor() as cur:
                cur.execute('SELECT DISTINCT branch_name FROM branches')
                locations = [row[0].replace("Shri Hospital - ", "") for row in cur.fetchall()]
            return ["Any"] + sorted(locations)
        except Exception as e:
            logging.error(f"Error fetching locations: {str(e)}")
            return ["Any"]
        finally:
            conn.close()
    def suggest_symptoms(self, text):
        text = text.lower().strip()
        if not text:
            return self.symptom_suggestions[:10]
        # Use difflib for fuzzy matching
        matches = difflib.get_close_matches(text, self.symptom_suggestions, n=5, cutoff=0.4)
        # Also include substring matches for partial typing
        substring_matches = [s for s in self.symptom_suggestions if text in s.lower()]
        # Combine and deduplicate
        suggestions = list(dict.fromkeys(matches + substring_matches))
        return suggestions[:5]
    def correct_symptoms(self, text):
        try:
            prompt = f"Correct typos in the symptom description and return the corrected text. If not a valid medical symptom, return 'Invalid symptoms': {text}"
            response = llm.invoke(prompt)
            corrected = response.content.strip()
            return corrected if corrected != "Invalid symptoms" else None
        except Exception as e:
            logging.error(f"Symptom correction error: {str(e)}")
            return None

    def validate_date(self, date_str):
        try:
            date_obj = datetime.strptime(date_str, "%d-%m-%Y")
            if date_obj.date() < datetime.now().date():
                return False
            return date_obj.strftime("%Y-%m-%d")
        except ValueError:
            return False

    def validate_time(self, time_str):
        if time_str.lower() == 'any':
            return True
        try:
            datetime.strptime(time_str, '%H:%M')
            return True
        except ValueError:
            return False

    def suggest_date(self, urgency):
        today = datetime.now()
        if "High" in urgency:
            return today.strftime("%d-%m-%Y")
        elif "Moderate" in urgency:
            return (today + timedelta(days=1)).strftime("%d-%m-%Y")
        else:
            return (today + timedelta(days=3)).strftime("%d-%m-%Y")

    def validate_mobile(self, mobile):
        return bool(re.match(r'^\d{10}$', mobile))

    def validate_name(self, name):
        return bool(re.match(r'^[A-Za-z\s]{2,}\s+[A-Za-z\s]{2,}$', name))

    def validate_duration(self, duration):
        if duration.lower() in ['none', 'unknown']:
            return True
        return bool(re.match(r'^\d+\s*(hours?|hrs?|minutes?|mins?|days?|weeks?|months?)$', duration, re.IGNORECASE))

    def check_for_skip(self, step):
        st.session_state.conversation_state['error_count'][step] = st.session_state.conversation_state['error_count'].get(step, 0) + 1
        if st.session_state.conversation_state['error_count'][step] >= self.max_errors:
            return "You're having trouble with this step. Click 'Skip' to start over or try again. 😊"
        return None

    def extract_intent(self, user_input):
        user_input_lower = user_input.lower().strip()
        cancel_keywords = ['cancel', 'cancle', 'cancellation', 'delete appointment', 'i want to cancel appointment']
        if any(fuzz.ratio(user_input_lower, kw) > 80 or kw in user_input_lower for kw in cancel_keywords):
            return "cancel"
        if any(word in user_input_lower for word in ['book', 'appointment', 'doctor', 'schedule', 'i want to book appointment']):
            return "book"
        if re.search(r'(my name is|name is|i am)\s+([A-Za-z\s]+)', user_input_lower):
            return "name"
        if any(word in user_input_lower for word in ['pain', 'fever', 'cough', 'anxiety', 'symptom']):
            return "symptoms"
        return "greeting"

    def process_message(self, user_input):
        user_input = user_input.strip()
        user_input_lower = user_input.lower()
        state = st.session_state.conversation_state
        name = state['patient_data'].get('name', 'friend')
        intent = self.extract_intent(user_input)

        if user_input_lower == 'skip':
            self.save_incomplete_appointment()  # <-- Save before reset
            self.reset_conversation()
            response = f"Conversation reset, {name}. How can I assist you today? 🌟\n1. Book an appointment\n2. Cancel an appointment"
            self.memory.save_context({"input": user_input}, {"output": response})
            return response

        state['last_intent'] = intent

        try:
            if state['step'] == 'cancellation':
                return self.handle_cancellation(user_input)
            if intent == "cancel":
                return self.handle_cancellation_request()

            if state['step'] == '':
                response = f"Welcome, {name}! 😊 Please choose an option:\n1. Book an appointment\n2. Cancel an appointment"
                self.memory.save_context({"input": user_input}, {"output": response})
                return response

            if user_input in ['1', '2']:
                if user_input == '1':
                    state['step'] = 'collect_name'
                    response = f"Let's book your appointment, {name}! 😄 Please provide your full name (e.g., 'Kapil Patil')."
                else:
                    state['step'] = 'cancellation'
                    response = f"Let's cancel your appointment, {name}. 😊 Please provide your slot ID (e.g., 'SLOT454945')."
                self.memory.save_context({"input": user_input}, {"output": response})
                return response

            if state['step'] == 'collect_name':
                return self.handle_name(user_input)
            elif state['step'] == 'collect_mobile':
                return self.handle_mobile(user_input)
            elif state['step'] == 'collect_symptoms':
                return self.handle_symptoms(user_input)
            elif state['step'] == 'collect_duration':
                return self.handle_duration(user_input)
            elif state['step'] == 'collect_history':
                return self.handle_history(user_input)
            elif state['step'] == 'collect_preferences':
                return self.handle_preferences(user_input)
            elif state['step'] == 'slot_selection':
                return self.handle_slot_selection(user_input)
            elif state['step'] == 'confirmation':
                return self.handle_confirmation(user_input_lower)

            response = f"Sorry, {name}, please select '1' to book or '2' to cancel. 😊"
            self.memory.save_context({"input": user_input}, {"output": response})
            return response
        except Exception as e:
            logging.error(f"Error in process_message: {str(e)}")
            response = f"Oops, something went wrong, {name}: {str(e)}. Click 'Skip' to start over. 😟"
            self.memory.save_context({"input": user_input}, {"output": response})
            return response

    def handle_name(self, user_input):
        state = st.session_state.conversation_state
        name = user_input.strip()
        if not self.validate_name(name):
            skip_message = self.check_for_skip('collect_name')
            response = skip_message or f"Please provide a valid full name (e.g., 'Kapil Patil'), {name}. 😊"
            self.memory.save_context({"input": user_input}, {"output": response})
            return response
        state['patient_data']['name'] = name
        state['step'] = 'collect_mobile'
        state['error_count']['collect_name'] = 0
        response = f"Thanks, {name}! 😄 Please provide your 10-digit mobile number (e.g., '1234567890')."
        self.memory.save_context({"input": user_input}, {"output": response})
        return response

    def handle_mobile(self, user_input):
        state = st.session_state.conversation_state
        name = state['patient_data'].get('name', 'friend')
        if not self.validate_mobile(user_input):
            skip_message = self.check_for_skip('collect_mobile')
            response = skip_message or f"Please provide a valid 10-digit mobile number, {name} (e.g., '1234567890'). 😊"
            self.memory.save_context({"input": user_input}, {"output": response})
            return response
        state['patient_data']['mobile'] = user_input
        state['step'] = 'collect_symptoms'
        state['error_count']['collect_mobile'] = 0
        response = f"Thanks, {name}! 😊 Please describe your symptoms (e.g., 'chest pain', 'headache'). Start typing for suggestions."
        self.memory.save_context({"input": user_input}, {"output": response})
        return response

    def handle_symptoms(self, user_input):
        state = st.session_state.conversation_state
        name = state['patient_data'].get('name', 'friend')
        corrected_symptoms = self.correct_symptoms(user_input)
        if not corrected_symptoms:
            skip_message = self.check_for_skip('collect_symptoms')
            response = skip_message or f"Please provide valid symptoms, {name}. Try again! 🙏"
            self.memory.save_context({"input": user_input}, {"output": response})
            return response
        state['patient_data']['symptoms'] = corrected_symptoms
        state['step'] = 'collect_duration'
        state['error_count']['collect_symptoms'] = 0
        response = f"Thanks, {name}. How long have you had {corrected_symptoms}? (e.g., '2 days', 'none')"
        self.memory.save_context({"input": user_input}, {"output": response})
        return response

    def handle_duration(self, user_input):
        state = st.session_state.conversation_state
        name = state['patient_data'].get('name', 'friend')
        if not self.validate_duration(user_input):
            skip_message = self.check_for_skip('collect_duration')
            response = skip_message or f"Please provide a valid duration, {name} (e.g., '2 days', 'none'). 😊"
            self.memory.save_context({"input": user_input}, {"output": response})
            return response
        state['patient_data']['duration'] = user_input.lower() if user_input.lower() in ['none', 'unknown'] else user_input
        state['step'] = 'collect_history'
        state['error_count']['collect_duration'] = 0
        response = f"Got it, {name}. Any relevant medical history? (e.g., 'diabetes', 'none')"
        self.memory.save_context({"input": user_input}, {"output": response})
        return response

    def handle_history(self, user_input):
        state = st.session_state.conversation_state
        name = state['patient_data'].get('name', 'friend')
        state['patient_data']['history'] = user_input.lower() if user_input.lower() == 'none' else user_input
        state['step'] = 'collect_preferences'
        state['error_count']['collect_history'] = 0
        triage_result = self.run_triage()
        if not triage_result:
            response = f"Sorry, {name}, I couldn't analyze your symptoms. Try again or click 'Skip'. 🙏"
            self.memory.save_context({"input": user_input}, {"output": response})
            return response
        state['triage_result'] = triage_result
        response = f"""Thank you, {name}. Here's your triage assessment:

- **Urgency**: {triage_result.get('urgency', 'Medium (5/10)')}
- **Recommendation**: {triage_result.get('recommendation', 'Consult a specialist soon.')}
- **Specialization**: {triage_result.get('specialization', 'General Medicine')}
- **Rationale**: {triage_result.get('rationale', 'Based on your symptoms and history.')}
- **Guidance**: {triage_result.get('guidance', 'Monitor symptoms and follow appointment instructions.')}
- **Alert**: {triage_result.get('alert', 'No immediate alerts.')}

Please select your preferences below to find an appointment! 🌟"""
        if "High" in triage_result.get('urgency', ''):
            st.warning(f"⚠️ Urgent: {triage_result.get('guidance', 'Call 911 if symptoms worsen.')}")
        self.memory.save_context({"input": user_input}, {"output": response})
        return response

    def run_triage(self):
        try:
            triage_input = {
                "symptoms": st.session_state.conversation_state['patient_data']['symptoms'],
                "duration": st.session_state.conversation_state['patient_data'].get('duration'),
                "history": st.session_state.conversation_state['patient_data'].get('history')
            }
            triage_result = self.triage_agent.invoke(json.dumps(triage_input))
            return {
                'urgency': triage_result.get('urgency', 'Medium (5/10)'),
                'recommendation': triage_result.get('recommendation', 'Consult a specialist.'),
                'specialization': triage_result.get('specialization', 'General Medicine'),
                'rationale': triage_result.get('rationale', f"Symptoms: {triage_input['symptoms']} for {triage_input['duration']}."),
                'guidance': triage_result.get('guidance', 'Monitor symptoms.'),
                'alert': triage_result.get('alert', 'No alerts.')
            }
        except Exception as e:
            logging.error(f"Triage error: {str(e)}")
            return None

    def handle_preferences(self, preferences):
        state = st.session_state.conversation_state
        name = state['patient_data'].get('name', 'friend')
        if isinstance(preferences, str):
            preferences_input = [pref.strip() for pref in preferences.split(',')]
            preferences_input += ['any'] * (6 - len(preferences_input))
        else:
            preferences_input = preferences

        date_pref = None
        time_pref = None
        gender_pref = "Any"
        location_pref = "Any"
        type_pref = "Any"
        insurance_pref = "Any"

        if preferences_input[0].lower() != 'any':
            validated_date = self.validate_date(preferences_input[0])
            if not validated_date:
                skip_message = self.check_for_skip('collect_preferences')
                response = skip_message or f"Invalid date, {name}. Use DD-MM-YYYY (e.g., '{self.suggest_date(state['triage_result'].get('urgency', ''))}'). 😊"
                self.memory.save_context({"input": str(preferences_input)}, {"output": response})
                return response
            date_pref = validated_date

        if preferences_input[1].lower() != 'any':
            if not self.validate_time(preferences_input[1]):
                skip_message = self.check_for_skip('collect_preferences')
                response = skip_message or f"Invalid time, {name}. Use HH:MM (e.g., '14:30') or 'any'. 😊"
                self.memory.save_context({"input": str(preferences_input)}, {"output": response})
                return response
            time_pref = preferences_input[1]

        if preferences_input[2].lower() != 'any':
            if preferences_input[2].title() not in self.gender_options:
                skip_message = self.check_for_skip('collect_preferences')
                response = skip_message or f"Invalid gender, {name}. Choose from {', '.join(self.gender_options)}. 😊"
                self.memory.save_context({"input": str(preferences_input)}, {"output": response})
                return response
            gender_pref = preferences_input[2].title()

        if preferences_input[3].lower() != 'any':
            locations = self.get_locations()
            if preferences_input[3].title() not in locations:
                skip_message = self.check_for_skip('collect_preferences')
                response = skip_message or f"Invalid location, {name}. Choose from {', '.join(locations)}. 😊"
                self.memory.save_context({"input": str(preferences_input)}, {"output": response})
                return response
            location_pref = preferences_input[3].title()

        if preferences_input[4].lower() != 'any':
            if preferences_input[4].title() not in self.appointment_types:
                skip_message = self.check_for_skip('collect_preferences')
                response = skip_message or f"Invalid appointment type, {name}. Choose from {', '.join(self.appointment_types)}. 😊"
                self.memory.save_context({"input": str(preferences_input)}, {"output": response})
                return response
            type_pref = preferences_input[4].title()

        if preferences_input[5].lower() != 'any':
            if preferences_input[5].title() not in self.insurance_options:
                skip_message = self.check_for_skip('collect_preferences')
                response = skip_message or f"Invalid insurance, {name}. Choose from {', '.join(self.insurance_options)}. 😊"
                self.memory.save_context({"input": str(preferences_input)}, {"output": response})
                return response
            insurance_pref = preferences_input[5].title()

        state['patient_data'].update({
            'date': date_pref,
            'preferred_time': time_pref,
            'gender': gender_pref,
            'location': location_pref,
            'appointment_type': type_pref,
            'insurance': insurance_pref
        })

        scheduling_result = self.run_scheduling()
        if scheduling_result:
            state['step'] = 'slot_selection'
            state['error_count']['collect_preferences'] = 0
            response = self.format_available_slots(scheduling_result)
            self.memory.save_context({"input": str(preferences_input)}, {"output": response})
            return response
        skip_message = self.check_for_skip('collect_preferences')
        response = skip_message or f"No slots found, {name}. Try different preferences or 'any'. 😊"
        self.memory.save_context({"input": str(preferences_input)}, {"output": response})
        return response

    def run_scheduling(self):
        try:
            triage_result = st.session_state.conversation_state.get('triage_result')
            patient_data = st.session_state.conversation_state['patient_data']
            scheduling_input = {
                "specialization": triage_result.get('specialization', 'Any'),
                "date": patient_data.get('date'),
                "is_telehealth": None if patient_data.get('appointment_type') == 'Any' else (patient_data.get('appointment_type') == 'Telehealth'),
                "gender": patient_data.get('gender', 'Any'),
                "location": None if patient_data.get('location') == 'Any' else patient_data.get('location'),
                "is_insurance": None if patient_data.get('insurance') == 'Any' else (patient_data.get('insurance') == 'Yes'),
                "urgency": triage_result.get('urgency', 'Medium (5/10)')
            }
            scheduling_result = self.scheduling_agent.invoke(
                json.dumps(scheduling_input),
                preferred_time=patient_data.get('preferred_time', None)
            )
            if isinstance(scheduling_result, list):
                scheduling_result = sorted(
                    scheduling_result,
                    key=lambda x: (
                        datetime.strptime(x.get('appointment', '').split(' on ')[1], '%Y-%m-%d') if ' on ' in x.get('appointment', '') else datetime.max,
                        x.get('time', '23:59')
                    )
                )[:3]
            st.session_state.conversation_state['scheduling_result'] = scheduling_result
            return scheduling_result
        except Exception as e:
            logging.error(f"Scheduling error: {str(e)}")
            return None

    def format_available_slots(self, slots):
        name = st.session_state.conversation_state['patient_data'].get('name', 'friend')
        if not slots or isinstance(slots, dict) and "error" in slots:
            response = f"No available slots found, {name}. Try different preferences or select 'any'. 😊"
            st.session_state.conversation_state['step'] = 'collect_preferences'
            return response + "\n\nPlease select different preferences below to try again. 😊"

        response = f"Here are the top 3 available slots, {name}:\n\n"
        for i, slot in enumerate(slots, 1):
            appointment = slot.get('appointment', '')
            location = slot.get('location', '')
            appointment_type = slot.get('type', '')
            time = slot.get('time', 'Not specified')
            slot_id = slot.get('slot_id')
            response += f"**Option {i} (Slot ID: {slot_id})**:\n"
            response += f"- Appointment: {appointment}\n"
            response += f"- Location: {location}\n"
            if appointment_type:
                response += f"- Type: {appointment_type}\n"
            response += f"- Time: {time}\n\n"
        response += f"Please select a slot by entering its number (e.g., '1'), {name}:"
        return response

    def handle_slot_selection(self, user_input):
        name = st.session_state.conversation_state['patient_data'].get('name', 'friend')
        try:
            slot_number = int(user_input.strip()) - 1
            scheduling_result = st.session_state.conversation_state['scheduling_result']
            if 0 <= slot_number < len(scheduling_result):
                selected_slot = scheduling_result[slot_number]
                st.session_state.conversation_state['selected_slot'] = selected_slot
                st.session_state.conversation_state['step'] = 'confirmation'
                st.session_state.conversation_state['error_count']['slot_selection'] = 0
                appointment = selected_slot.get('appointment', '')
                location = selected_slot.get('location', '')
                appointment_type = selected_slot.get('type', '')
                slot_id = selected_slot.get('slot_id')
                instructions = selected_slot.get('instructions', 'Arrive 15 minutes early.')
                response = f"""Great choice, {name}! You've selected:

- **Appointment**: {appointment} (30-minute consultation)
- **Location**: {location}
- **Type**: {appointment_type or 'Not specified'}
- **Slot ID**: {slot_id}
- **Instructions**: {instructions}

Please type 'Confirm' to book or 'Cancel' to go back."""
                self.memory.save_context({"input": user_input}, {"output": response})
                return response
            skip_message = self.check_for_skip('slot_selection')
            response = skip_message or f"Please select a valid option number, {name}. 😊"
            self.memory.save_context({"input": user_input}, {"output": response})
            return response
        except ValueError:
            skip_message = self.check_for_skip('slot_selection')
            response = skip_message or f"Please enter a number (e.g., '1'), {name}. 😊"
            self.memory.save_context({"input": user_input}, {"output": response})
            return response

    def handle_confirmation(self, user_input):
        name = st.session_state.conversation_state['patient_data'].get('name', 'friend')
        if user_input.lower() == 'confirm':
            return self.confirm_appointment()
        elif user_input.lower() == 'cancel':
            self.save_incomplete_appointment()
            self.reset_conversation()
            response = f"No worries, {name}, I've cancelled the booking. Please choose:\n1. Book an appointment\n2. Cancel an appointment"
            self.memory.save_context({"input": user_input}, {"output": response})
            return response
        skip_message = self.check_for_skip('confirmation')
        response = skip_message or f"Please type 'Confirm' or 'Cancel', {name}. 😊"
        self.memory.save_context({"input": user_input}, {"output": response})
        return response

    def confirm_appointment(self):
        name = st.session_state.conversation_state['patient_data'].get('name', '')
        try:
            selected_slot = st.session_state.conversation_state['selected_slot']
            patient_data = st.session_state.conversation_state['patient_data']
            slot_id = selected_slot.get('slot_id')
            logging.info(f"Confirming appointment for slot: {slot_id}")

            if not self.check_slot_status(slot_id):
                response = f"Booking error, {name}: Slot {slot_id} is not available. 😟 Try again or click 'Skip'."
                self.memory.save_context({"input": "confirm"}, {"output": response})
                return response

            date_str = selected_slot.get('date', '')
            time_str = selected_slot.get('time', '')
            if not date_str or not time_str:
                logging.error(f"Missing date or time in selected_slot: {selected_slot}")
                response = f"Booking error, {name}: Invalid slot details. 😟 Try again or click 'Skip'."
                self.memory.save_context({"input": "confirm"}, {"output": response})
                return response

            try:
                time_formatted = time_str if time_str.lower() == 'any' or re.match(r'^\d{2}:\d{2}$', time_str) else datetime.strptime(time_str, '%I:%M %p').strftime('%H:%M')
            except ValueError:
                logging.error(f"Invalid time format: {time_str}")
                response = f"Booking error, {name}: Invalid time format. 😟 Try again or click 'Skip'."
                self.memory.save_context({"input": "confirm"}, {"output": response})
                return response

            appointment_details = {
                "patient_id": str(uuid.uuid4()),
                "dr_id": selected_slot.get('dr_id', 'Unknown'),
                "branch_id": selected_slot.get('branch_id', ''),
                "patient_name": patient_data.get('name', 'Unknown'),
                "patient_mobile_number": patient_data.get('mobile', 'Unknown'),
                "date": date_str,
                "time": time_formatted,
                "symptoms": patient_data.get('symptoms', 'Not specified'),
                "slot_id": slot_id
            }

            if not all([appointment_details[key] != 'Unknown' for key in ['dr_id', 'patient_name', 'patient_mobile_number']]):
                logging.error(f"Invalid appointment details: {appointment_details}")
                response = f"Booking error, {name}: Missing required information. 😟 Try again or click 'Skip'."
                return response
            try:
                appointment_result = appointment_manager(json.dumps(appointment_details))
                if isinstance(appointment_result, dict) and "error" in appointment_result:
                    logging.error(f"Appointment manager error: {appointment_result['error']}")
                    response = f"Booking error, {name}: {appointment_result['error']}. 😟 Try again or click 'Skip'."
                    self.memory.save_context({"input": "confirm"}, {"output": response})
                    return response
            except Exception as e:
                logging.error(f"Appointment manager invocation failed: {str(e)}")
                response = f"Booking error, {name}: {str(e)}. 😟 Try again or click 'Skip'."
                self.memory.save_context({"input": "confirm"}, {"output": response})
                return response

            notification_result = {}
            try:
                notification_result = self.notification_agent.invoke(json.dumps(selected_slot))
            except Exception as e:
                logging.error(f"Notification error: {str(e)}")
                notification_result = {'sms_message': 'Failed to send SMS', 'email_message': 'Failed to send email'}

            location = selected_slot.get('location', '')
            appointment_type = selected_slot.get('type', '')
            instructions = selected_slot.get('instructions', 'Arrive 15 minutes early.')
            if selected_slot.get('is_insurance', False):
                instructions += " Please bring your insurance card."

            success_message = f"""🎉 Appointment Confirmed!

- **Patient Name**: {name}
- **Appointment**: {selected_slot.get('appointment', '')}
- **Location**: {location}
- **Type**: {appointment_type or 'Not specified'}
- **Date**: {date_str}
- **Time**: {time_formatted}
- **Slot ID**: {slot_id}
- **Symptoms**: {patient_data.get('symptoms', 'Not specified')}
- **Instructions**: {instructions}
- **Notifications**:
  - SMS: {notification_result.get('sms_message', 'Sent')}
  - Email: {notification_result.get('email_message', 'Sent')}
- **System Updates**: EHR updated for {name}.

You're all set, {name}!  Please choose:\n1. Book an appointment\n2. Cancel an appointment"""
            st.success(success_message)
            self.memory.save_context({"input": "confirm"}, {"output": success_message})
            self.reset_conversation()
            return success_message

        except Exception as e:
            logging.error(f"Error confirming appointment: {str(e)}")
            response = f"Sorry, {name}, something went wrong: {str(e)}. 🙏 Click 'Skip' to start over."
            self.memory.save_context({"input": "confirm"}, {"output": response})
            return response

    def handle_cancellation_request(self):
        name = st.session_state.conversation_state['patient_data'].get('name', '')
        st.session_state.conversation_state['step'] = 'cancellation'
        response = f"Let's cancel your appointment, {name}. 😊 Please provide your slot ID (e.g., 'SLOT454945'):"
        self.memory.save_context({"input": "cancel"}, {"output": response})
        return response

    def handle_cancellation(self, user_input):
        name = st.session_state.conversation_state['patient_data'].get('name', '')
        slot_id = user_input.strip()
        try:
            if not slot_id:
                skip_message = self.check_for_skip('cancellation')
                response = skip_message or f"Please provide a valid slot ID, {name}. 😊"
                self.memory.save_context({"input": user_input}, {"output": response})
                return response

            conn = self.get_db_connection()
            if not conn:
                logging.error("Failed to connect to database for cancellation")
                response = f"Error checking appointment, {name}. 😟 Try again later."
                self.memory.save_context({"input": user_input}, {"output": response})
                return response

            try:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        SELECT patient_id, branch_id, patient_name, patient_mobile_number, date, time, symptoms
                        FROM appointments
                        WHERE slot_id = %s
                        """,
                        (slot_id,)
                    )
                    appointment = cur.fetchone()
                if not appointment:
                    skip_message = self.check_for_skip('cancellation')
                    response = skip_message or f"No appointment found for slot {slot_id}, {name}. 😊 Please check the slot ID."
                    self.memory.save_context({"input": user_input}, {"output": response})
                    return response

                appointment_details = {
                    'patient_id': appointment[0],
                    'branch_id': appointment[1],
                    'patient_name': appointment[2],
                    'patient_mobile_number': appointment[3],
                    'date': appointment[4],
                    'time': appointment[5],
                    'symptoms': appointment[6]
                }
            except Exception as e:
                logging.error(f"Error querying appointments: {str(e)}")
                response = f"Error checking appointment, {name}: {str(e)}. 😟 Try again later."
                self.memory.save_context({"input": user_input}, {"output": response})
                return response
            finally:
                conn.close()
            try:
                cancellation_result = cancellation_manager_by_slot(json.dumps({"slot_id": slot_id}))
                if isinstance(cancellation_result, dict) and "error" in cancellation_result:
                    logging.error(f"Cancellation error: {cancellation_result['error']}")
                    response = f"Error cancelling, {name}: {cancellation_result['error']}. 😟"
                    self.memory.save_context({"input": user_input}, {"output": response})
                    return response
            except Exception as e:
                logging.error(f"Cancellation manager invocation failed: {str(e)}")
                response = f"Error cancelling, {name}: {str(e)}. 😟 Try again later."
                self.memory.save_context({"input": user_input}, {"output": response})
                return response

            success_message = f"""🎟 Appointment Cancelled!

- **Patient Name**: {appointment_details.get('patient_name', name)}
- **Slot ID**: {slot_id}
- **Date**: {appointment_details.get('date', 'N/A')}
- **Time**: {appointment_details.get('time', 'N/A')}
- **Symptoms**: {appointment_details.get('symptoms', 'N/A')}
- **Branch**: {appointment_details.get('branch_id', 'N/A')}
- **Cancellation Time**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **Status**: Cancelled

Please choose:\n1. Book an appointment\n2. Cancel an appointment"""
            st.success(success_message)
            self.memory.save_context({"input": user_input}, {"output": success_message})
            self.reset_conversation()
            return success_message

        except Exception as e:
            logging.error(f"Error cancelling appointment: {str(e)}")
            response = f"Error cancelling, {name}: {str(e)}. 😟 Click 'Skip' to start over."
            self.memory.save_context({"input": user_input}, {"output": response})
            return response

    def reset_conversation(self):
        st.session_state.conversation_state = {
            'step': '',
            'patient_data': {},
            'triage_result': None,
            'scheduling_result': [],
            'selected_slot': None,
            'appointment_result': None,
            'notification_result': None,
            'error_count': {},
            'chat_history': [],
            'triage_message': None,
            'last_intent': None
        }
        self.memory.clear()

def main():
    st.set_page_config(page_title="HealthConnect - Appointment System", page_icon="🏥", layout="wide")
    logging.info("Rendering main UI")
    st.title("🩺 HealthConnect - Your Smart Healthcare Assistant")
    st.markdown("Welcome! I'm HealthConnect, here to help with your doctor appointments. 😊")

    if 'conversation_state' not in st.session_state:
        st.session_state.conversation_state = {
            'step': '',
            'patient_data': {},
            'triage_result': None,
            'scheduling_result': [],
            'selected_slot': None,
            'appointment_result': None,
            'notification_result': None,
            'error_count': {},
            'chat_history': [],
            'triage_message': None,
            'last_intent': None
        }

    st.markdown("""
    <style>
        .user-message {
            background-color: #1976d2;
            color: white;
            border-radius: 10px;
            padding: 10px;
            margin: 10px 0;
            max-width: 70%;
            float: right;
            clear: both;
        }
        .bot-message {
            background-color: #f5f5f5;
            color: #333;
            border-radius: 10px;
            padding: 10px;
            margin: 10px 0;
            max-width: 70%;
            float: left;
            clear: both;
        }
        .stButton>button {
            background-color: #4CAF50;
            color: white;
            border-radius: 5px;
            margin-right: 5px;
        }
        .success-box {
            border: 2px solid #4CAF50;
            background-color: #e8f5e9;
            padding: 15px;
            border-radius: 10px;
            margin: 10px 0;
        }
    </style>
    """, unsafe_allow_html=True)

    chatbot = HealthcareChatbot()
    state = st.session_state.conversation_state

    with st.container():
        st.button("Quit", on_click=lambda: (
            state['chat_history'].append(("bot", "Thanks for visiting HealthConnect! 😊 Take care!")),
            chatbot.reset_conversation(),
            st.rerun()
        ))

        with st.container():
            if not state['step']:
                st.subheader("What would you like to do?")
                action = st.radio(
                    "Please select an option:",
                    [
                        "1. I want to book an appointment with a doctor",
                        "2. I want to cancel the appointment"
                    ],
                    key="main_action"
                )
                if st.button("Continue"):
                    if action.startswith("1"):
                        state['step'] = 'collect_name'
                        response = "Let's book your appointment!  Please provide your full name (e.g., 'Kapil Patil')."
                        state['chat_history'].append(("bot", response))
                        st.rerun()
                    elif action.startswith("2"):
                        state['step'] = 'cancellation'
                        response = "Let's cancel your appointment. 😊 Please provide your slot ID (e.g., 'SLOT454945')."
                        state['chat_history'].append(("bot", response))
                        st.rerun()

        if state['triage_message']:
            st.markdown(f'<div class="bot-message">{state["triage_message"]}</div>', unsafe_allow_html=True)
            
        # --- Chat history and input form ---
        with st.container():
            for sender, message in state['chat_history']:
                st.markdown(f'<div class="{sender}-message">{message}</div>', unsafe_allow_html=True)
            with st.form(key="user_input_form", clear_on_submit=True):
                step = state['step']
                if step == 'collect_name':
                    input_label = "Enter your full name"
                    input_placeholder = "e.g., Kapil Patil"
                elif step == 'collect_mobile':
                    input_label = "Enter your 10-digit mobile number"
                    input_placeholder = "e.g., 1234567890"
                elif step == 'collect_symptoms':
                    input_label = "Describe your symptoms"
                    input_placeholder = "e.g., chest pain, headache, fever"
                elif step == 'collect_duration':
                    input_label = "How long have you had these symptoms?"
                    input_placeholder = "e.g., 2 days, none"
                elif step == 'collect_history':
                    input_label = "Any relevant medical history?"
                    input_placeholder = "e.g., diabetes, none"
                elif step == 'cancellation':
                    input_label = "Enter your slot ID to cancel"
                    input_placeholder = "e.g., SLOT454945"
                else:
                    input_label = "Type your message"
                    input_placeholder = "Describe your symptoms or type your request..."

                user_input = st.text_input(
                    input_label,
                    placeholder=input_placeholder,
                    key="main_input"
                )

                # --- AUTOSUGGESTION FOR SYMPTOMS ---
                if step == 'collect_symptoms':
                    suggestions = []
                    if user_input:
                        suggestions = chatbot.suggest_symptoms(user_input)
                    else:
                        # Show top 10 common symptoms if nothing typed
                        suggestions = chatbot.symptom_suggestions[:100]
                    if suggestions:
                        selected_suggestion = st.selectbox("Suggestions:", suggestions, key="symptom_suggestion_select")
                        if selected_suggestion and selected_suggestion != user_input:
                            user_input = selected_suggestion

                col1, col2 = st.columns(2)
                submit_clicked = col1.form_submit_button("Submit")
                skip_clicked = col2.form_submit_button("Skip")

                if submit_clicked and user_input:
                    try:
                        with st.spinner("Processing..."):
                            if step == 'cancellation':
                                response = chatbot.handle_cancellation(user_input)
                            else:
                                response = chatbot.process_message(user_input)
                        state['chat_history'].append(("user", user_input))
                        state['chat_history'].append(("bot", response))
                        state['triage_message'] = None
                        st.rerun()
                    except Exception as e:
                        logging.error(f"Error processing input: {e}")
                        st.error(f"Sorry, error: {e}. Click 'Skip' to try again.")
                elif skip_clicked:
                    response = chatbot.process_message("skip")
                    state['chat_history'].append(("user", "Skip"))
                    state['chat_history'].append(("bot", response))
                    st.rerun()

        # --- Preferences form BELOW chat history ---
        if state['step'] == 'collect_preferences':
            with st.expander("Appointment Preferences", expanded=not state['scheduling_result']):
                st.subheader("Select Your Preferences")
                with st.form(key="preferences_form", clear_on_submit=True):
                    suggested_date = chatbot.suggest_date(state['triage_result'].get('urgency', ''))
                    date_obj = datetime.strptime(suggested_date, "%d-%m-%Y")
                    date = st.date_input("Preferred Date", value=date_obj, min_value=datetime.now().date())
                    time = st.text_input("Preferred Time (HH:MM or 'any')", value="any")
                    gender = st.selectbox("Doctor Gender", options=chatbot.gender_options)
                    location = st.selectbox("Location", options=chatbot.get_locations())
                    appointment_type = st.selectbox("Appointment Type", options=chatbot.appointment_types)
                    insurance = st.selectbox("Insurance", options=chatbot.insurance_options)
                    submit_prefs = st.form_submit_button("Find Slots")
                    if submit_prefs:
                        date_str = date.strftime("%d-%m-%Y") if date else ""
                        prefs_input = [date_str, time, gender, location, appointment_type, insurance]
                        try:
                            with st.spinner("Searching for slots..."):
                                response = chatbot.handle_preferences(prefs_input)
                            state['chat_history'].append(("user", f"{date_str}, {time}, {gender}, {location}, {appointment_type}, {insurance}"))
                            state['chat_history'].append(("bot", response))
                            state['triage_message'] = None
                            st.rerun()
                        except Exception as e:
                            logging.error(f"Error handling preferences: {str(e)}")
                            st.error(f"Oops! Something went wrong: {str(e)}")

        if state['step'] == 'slot_selection' and state['scheduling_result']:
            st.subheader("Choose Your Appointment Slot")
            for i, slot in enumerate(state['scheduling_result'], 1):
                slot_label = f"Slot {i}: {slot.get('appointment', '')}, {slot.get('location', '')}, {slot.get('type', '')}, {slot.get('time', 'Not specified')}"
                if st.button(slot_label, key=f"slot_{i}"):
                    try:
                        with st.spinner("Processing slot..."):
                            response = chatbot.handle_slot_selection(str(i))
                        state['chat_history'].append(("user", f"Slot {i}"))
                        state['chat_history'].append(("bot", response))
                        st.rerun()
                    except Exception as e:
                        logging.error(f"Error processing slot: {e}")
                        st.error(f"Error selecting slot: {e}. Try again.")

        if state['step'] == 'confirmation':
            st.subheader("Confirm Your Appointment")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Confirm"):
                    try:
                        with st.spinner("Confirming appointment..."):
                            response = chatbot.handle_confirmation("confirm")
                        state['chat_history'].append(("user", "Confirm"))
                        state['chat_history'].append(("bot", response))
                        st.rerun()
                    except Exception as e:
                        logging.error(f"Error confirming booking: {e}")
                        st.error(f"Sorry, error: {e}")
            with col2:
                if st.button("Cancel"):
                    try:
                        with st.spinner("Canceling selection..."):
                            response = chatbot.handle_confirmation("cancel")
                        state['chat_history'].append(("user", "Cancel"))
                        state['chat_history'].append(("bot", response))
                        st.rerun()
                    except Exception as e:
                        logging.error(f"Error canceling selection: {e}")
                        st.error(f"Sorry, error: {e}")

if __name__ == "__main__":
    main()