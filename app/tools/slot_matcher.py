# import psycopg2
# from dotenv import load_dotenv
# import os
# import pandas as pd
# from datetime import datetime, timedelta
# import json
# import re
# from langchain.tools import Tool

# load_dotenv()

# def get_db_connection():
#     return psycopg2.connect(
#         user=os.getenv('DB_USER'),
#         password=os.getenv('DB_PASSWORD'),
#         host=os.getenv('DB_HOST'),
#         port=os.getenv('DB_PORT'),
#         database=os.getenv('DB_NAME')
#     )

# def get_location_pincode(location):
#     if not location or location == "Any":
#         return None
#     with get_db_connection() as conn:
#         with conn.cursor() as cur:
#             cur.execute("SELECT pincode FROM branches WHERE branch_name ILIKE %s", (f'%{location}%',))
#             result = cur.fetchone()
#             return result[0] if result else None

# def parse_urgency(urgency_str):
#     match = re.search(r'\((\d+)/10\)', urgency_str)
#     return int(match.group(1)) if match else 5

# def get_date_range(urgency):
#     today = datetime.now()
#     if urgency >= 9:
#         return [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(2)]
#     elif urgency >= 7:
#         return [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(1, 3)]
#     elif urgency >= 4:
#         return [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(2, 4)]
#     else:
#         return [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(3, 6)]

# def get_time_of_day_range(time_of_day):
#     if time_of_day == "Morning":
#         return ("06:00", "11:59")
#     elif time_of_day == "Afternoon":
#         return ("12:00", "16:59")
#     elif time_of_day == "Evening":
#         return ("17:00", "20:59")
#     elif time_of_day == "Night":
#         return ("21:00", "23:59")
#     return ("00:00", "23:59")

# @st.cache_data(ttl=300)
# def slot_matcher(query, time_of_day="Any"):
#     print(f"SlotMatcher input: {query}, Time of Day: {time_of_day}")
#     if isinstance(query, str):
#         query = json.loads(query)
#     if isinstance(query, list) and query:
#         query = query[0]
    
#     if not isinstance(query, dict):
#         print(f"Error: Expected dictionary, got {type(query)}: {query}")
#         return {"error": "Invalid query format: Expected dictionary"}
    
#     specialization = query.get("specialization")
#     preferred_date = query.get("date")
#     is_telehealth = query.get("is_telehealth")
#     gender = query.get("gender")
#     location = query.get("location")
#     is_insurance = query.get("is_insurance")
#     urgency = parse_urgency(query.get("urgency", "Medium (5/10)"))
    
#     pincode = get_location_pincode(location) if location else None
#     current_time = datetime.now()
#     buffer_time = (current_time + timedelta(hours=1)).strftime("%H:%M")
#     dates_to_try = [datetime.strptime(preferred_date, "%d-%m-%Y").strftime("%Y-%m-%d")] if preferred_date else get_date_range(urgency)
#     insurance_values = [True, False] if is_insurance is None else [is_insurance]
#     telehealth_values = [True, False] if is_telehealth is None else [is_telehealth]
#     time_start, time_end = get_time_of_day_range(time_of_day)
    
#     results = []
#     for date in dates_to_try:
#         for ins in insurance_values:
#             for th in telehealth_values:
#                 sql = """
#                 SELECT s.slot_id, s.dr_id, d."Name", d.specialisation, s.date, s.start_time, 
#                        b.branch_name, b.branch_address, b.pincode, b.branch_id, s.is_telehealth, b.is_insurance
#                 FROM slots s
#                 JOIN doctors d ON s.dr_id = d.dr_id
#                 JOIN branches b ON s.branch_id = b.branch_id
#                 WHERE s.status = 'Available'
#                 AND s.date = %s
#                 AND s.start_time BETWEEN %s AND %s
#                 """
#                 params = [date, time_start, time_end]
                
#                 if date == current_time.strftime("%Y-%m-%d"):
#                     sql += " AND s.start_time > %s"
#                     params.append(buffer_time)
                
#                 if specialization:
#                     sql += " AND d.specialisation ILIKE %s"
#                     params.append(specialization)
                
#                 if gender and gender != "Any":
#                     sql += " AND d.gender ILIKE %s"
#                     params.append(gender)
                
#                 if pincode:
#                     sql += " AND b.pincode = %s"
#                     params.append(str(pincode))
                
#                 if is_insurance is not None:
#                     sql += " AND b.is_insurance = %s"
#                     params.append(ins)
                
#                 if is_telehealth is not None:
#                     sql += " AND s.is_telehealth = %s"
#                     params.append(th)
                
#                 sql += " ORDER BY s.start_time LIMIT 3"
                
#                 print(f"SQL Query: {sql}")
#                 print(f"Params: {params}")
                
#                 try:
#                     with get_db_connection() as conn:
#                         with conn.cursor() as cur:
#                             cur.execute(sql, params)
#                             result = cur.fetchall()
#                             print(f"Query Result: {result}")
#                             columns = [desc[0] for desc in cur.description]
#                             result_df = pd.DataFrame(result, columns=columns) if result else pd.DataFrame()
#                 except Exception as e:
#                     print(f"Database error: {str(e)}")
#                     return {"error": f"Database query failed: {str(e)}"}
                
#                 if not result_df.empty:
#                     for _, row in result_df.iterrows():
#                         doctor_name = row['Name'].replace('Dr. ', '')
#                         time_display = row['start_time']
#                         try:
#                             time_obj = datetime.strptime(time_display, '%H:%M')
#                             time_formatted = time_obj.strftime('%I:%M %p').lower()
#                         except ValueError:
#                             time_formatted = time_display
#                         slot_info = {
#                             "slot_id": row['slot_id'],
#                             "dr_id": row['dr_id'],
#                             "branch_id": row['branch_id'],
#                             "appointment": f"Dr. {doctor_name}, {row['specialisation']}, {time_formatted} on {row['date']}",
#                             "location": f"{row['branch_address']}, {row['pincode']}",
#                             "type": "In-person" if not row['is_telehealth'] else "Telehealth" if is_telehealth is not None else None,
#                             "insurance": row['is_insurance'] if is_insurance is not None else None,
#                             "instructions": "Arrive 15 minutes early" if not row['is_telehealth'] else "Check email for Zoom link",
#                             "ehr_update": f"Patient booked for {row['specialisation'].lower()} evaluation",
#                             "time_of_day": time_of_day if time_of_day != "Any" else get_time_of_day_category(time_display)
#                         }
#                         results.append(slot_info)
    
#     if results:
#         unique_times = []
#         filtered_results = []
#         for r in results:
#             time = r['appointment'].split(', ')[2].split(' on ')[0]
#             if time not in unique_times:
#                 unique_times.append(time)
#                 filtered_results.append(r)
#                 if len(filtered_results) == 3:
#                     break
#         return filtered_results
#     return {"error": f"No available slots found for {specialization or 'any specialization'} on {dates_to_try[0]}. Try a different date or time."}

# def get_time_of_day_category(time_str):
#     try:
#         hour = int(time_str.split(':')[0])
#         if 6 <= hour < 12:
#             return "Morning"
#         elif 12 <= hour < 17:
#             return "Afternoon"
#         elif 17 <= hour < 21:
#             return "Evening"
#         else:
#             return "Night"
#     except:
#         return "Any"

# def slot_matcher_wrapper(query, **kwargs):
#     time_of_day = kwargs.get('time_of_day', 'Any')
#     return slot_matcher(query, time_of_day=time_of_day)

# slot_matcher_tool = Tool(
#     name="SlotMatcher",
#     func=slot_matcher_wrapper,
#     description="Matches up to 3 available doctor slots based on specialization, date, telehealth, gender, location, insurance, urgency, and time of day."
# )


# import psycopg2
# from dotenv import load_dotenv
# import os
# import pandas as pd
# from datetime import datetime, timedelta
# import json
# import re
# from langchain.tools import Tool
# import logging

# load_dotenv()

# # Configure logging
# logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# def get_db_connection():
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

# def get_location_pincode(location):
#     if not location or location == "Any":
#         return None
#     with get_db_connection() as conn:
#         with conn.cursor() as cur:
#             cur.execute("SELECT pincode FROM branches WHERE branch_name ILIKE %s", (f'%{location}%',))
#             result = cur.fetchone()
#             return result[0] if result else None

# def parse_urgency(urgency_str):
#     match = re.search(r'\((\d+)/10\)', urgency_str)
#     return int(match.group(1)) if match else 5

# def get_date_range(urgency):
#     today = datetime.now()
#     if urgency >= 9:
#         return [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(2)]
#     elif urgency >= 7:
#         return [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(1, 3)]
#     elif urgency >= 4:
#         return [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(2, 4)]
#     else:
#         return [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(3, 6)]

# def get_time_of_day_range(time_of_day):
#     if time_of_day == "Morning":
#         return ("06:00", "11:59")
#     elif time_of_day == "Afternoon":
#         return ("12:00", "16:59")
#     elif time_of_day == "Evening":
#         return ("17:00", "20:59")
#     elif time_of_day == "Night":
#         return ("21:00", "23:59")
#     return ("00:00", "23:59")

# def slot_matcher(query, time_of_day="Any"):
#     logging.info(f"SlotMatcher input: {query}, Time of Day: {time_of_day}")
#     if isinstance(query, str):
#         try:
#             query = json.loads(query)
#         except json.JSONDecodeError as e:
#             logging.error(f"Invalid JSON input: {str(e)}")
#             return {"error": "Invalid JSON input"}
#     if isinstance(query, list) and query:
#         query = query[0]
    
#     if not isinstance(query, dict):
#         logging.error(f"Expected dictionary, got {type(query)}: {query}")
#         return {"error": "Invalid query format: Expected dictionary"}
    
#     specialization = query.get("specialization")
#     preferred_date = query.get("date")
#     is_telehealth = query.get("is_telehealth")
#     gender = query.get("gender")
#     location = query.get("location")
#     is_insurance = query.get("is_insurance")
#     urgency = parse_urgency(query.get("urgency", "Medium (5/10)"))
    
#     pincode = get_location_pincode(location) if location else None
#     current_time = datetime.now()
#     buffer_time = (current_time + timedelta(hours=1)).strftime("%H:%M")
#     dates_to_try = [preferred_date] if preferred_date else get_date_range(urgency)
#     insurance_values = [True, False] if is_insurance is None else [is_insurance]
#     telehealth_values = [True, False] if is_telehealth is None else [is_telehealth]
#     time_start, time_end = get_time_of_day_range(time_of_day)
    
#     results = []
#     for date in dates_to_try:
#         for ins in insurance_values:
#             for th in telehealth_values:
#                 sql = """
#                 SELECT s.slot_id, s.dr_id, d."Name", d.specialisation, s.date, s.start_time, 
#                        b.branch_name, b.branch_address, b.pincode, b.branch_id, s.is_telehealth, b.is_insurance
#                 FROM slots s
#                 JOIN doctors d ON s.dr_id = d.dr_id
#                 JOIN branches b ON s.branch_id = b.branch_id
#                 WHERE s.status = 'Available'
#                 AND s.date = %s
#                 AND s.start_time BETWEEN %s AND %s
#                 """
#                 params = [date, time_start, time_end]
                
#                 if date == current_time.strftime("%Y-%m-%d"):
#                     sql += " AND s.start_time > %s"
#                     params.append(buffer_time)
                
#                 if specialization:
#                     sql += " AND d.specialisation ILIKE %s"
#                     params.append(specialization)
                
#                 if gender and gender != "Any":
#                     sql += " AND d.gender ILIKE %s"
#                     params.append(gender)
                
#                 if pincode:
#                     sql += " AND b.pincode = %s"
#                     params.append(str(pincode))
                
#                 if is_insurance is not None:
#                     sql += " AND b.is_insurance = %s"
#                     params.append(ins)
                
#                 if is_telehealth is not None:
#                     sql += " AND s.is_telehealth = %s"
#                     params.append(th)
                
#                 sql += " ORDER BY s.start_time LIMIT 3"
                
#                 logging.info(f"SQL Query: {sql}")
#                 logging.debug(f"Params: {params}")
                
#                 try:
#                     with get_db_connection() as conn:
#                         with conn.cursor() as cur:
#                             cur.execute(sql, params)
#                             result = cur.fetchall()
#                             logging.info(f"Query Result: {result}")
#                             columns = [desc[0] for desc in cur.description]
#                             result_df = pd.DataFrame(result, columns=columns) if result else pd.DataFrame()
#                 except Exception as e:
#                     logging.error(f"Database error: {str(e)}")
#                     return {"error": f"Database query failed: {str(e)}"}
                
#                 if not result_df.empty:
#                     for _, row in result_df.iterrows():
#                         doctor_name = row['Name'].replace('Dr. ', '')
#                         time_display = row['start_time']
#                         try:
#                             time_obj = datetime.strptime(time_display, '%H:%M')
#                             time_formatted = time_obj.strftime('%I:%M %p').lower()
#                         except ValueError:
#                             time_formatted = time_display
#                         slot_info = {
#                             "slot_id": str(row['slot_id']),
#                             "dr_id": str(row['dr_id']),
#                             "branch_id": str(row['branch_id']),
#                             "appointment": f"Dr. {doctor_name}, {row['specialisation']}, {time_formatted} on {row['date']}",
#                             "date": str(row['date']),
#                             "location": f"{row['branch_address']}, {row['pincode']}",
#                             "type": "In-person" if not row['is_telehealth'] else "Telehealth",
#                             "insurance": str(row['is_insurance']),
#                             "instructions": "Arrive 15 minutes early" if not row['is_telehealth'] else "Check email for Zoom link",
#                             "ehr_update": f"Patient booked for {row['specialisation'].lower()}",
#                             "time_of_day": time_of_day if time_of_day != "Any" else get_time_of_day_category(row['start_time'])
#                         }
#                         results.append(slot_info)
    
#     if results:
#         unique_times = []
#         filtered_results = []
#         for r in results:
#             time = r['appointment'].split(', ')[2].split(' on ')[0]
#             if time not in unique_times:
#                 unique_times.append(time)
#                 filtered_results.append(r)
#                 if len(filtered_results) == 3:
#                     break
#         logging.info(f"Filtered results: {filtered_results}")
#         return filtered_results
#     return {
#         "error": f"No available slots found for {specialization or 'any specialization'} on {dates_to_try[0]}. "
#                  f"Try a different date or time."
#     }

# def get_time_of_day_category(time_str):
#     try:
#         hour = int(time_str.split(':')[0])
#         if 6 <= hour < 12:
#             return "Morning"
#         elif 12 <= hour < 17:
#             return "Afternoon"
#         elif 17 <= hour < 21:
#             return "Evening"
#         else:
#             return "Night"
#     except:
#         return "Any"

# def slot_matcher_wrapper(query, **kwargs):
#     time_of_day = kwargs.get('time_of_day', 'Any')
#     return slot_matcher(query, time_of_day=time_of_day)

# slot_matcher_tool = Tool(
#     name="SlotMatcher",
#     func=slot_matcher_wrapper,
#     description="""
#     Matches up to 3 available doctor slots based on specialization, date, time of day, telehealth, 
#     gender, location, insurance, and urgency. 
#     Input: JSON string or dict with specialization (optional), date (YYYY-MM-DD or null), 
#            time_of_day (Morning/Afternoon/Evening/Night/Any), is_telehealth (true/false/null), 
#            gender (Male/Female/Any), location (string or Any), is_insurance (true/false/null), 
#            urgency (e.g., 'Medium (5/10)').
#     Output: List of up to 3 slot dictionaries or an error message.
#     """
# )


# import psycopg2
# from dotenv import load_dotenv
# import os
# import pandas as pd
# from datetime import datetime, timedelta
# import json
# import re
# from langchain.tools import Tool
# import logging

# load_dotenv()

# # Configure logging
# logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# def get_db_connection():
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

# def get_location_pincode(location):
#     if not location or location == "Any":
#         return None
#     with get_db_connection() as conn:
#         with conn.cursor() as cur:
#             cur.execute("SELECT pincode FROM branches WHERE branch_name ILIKE %s", (f'%{location}%',))
#             result = cur.fetchone()
#             return result[0] if result else None

# def parse_urgency(urgency_str):
#     match = re.search(r'\((\d+)/10\)', urgency_str)
#     return int(match.group(1)) if match else 5

# def get_date_range(urgency):
#     today = datetime.now()
#     if urgency >= 9:
#         return [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(2)]
#     elif urgency >= 7:
#         return [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(1, 3)]
#     elif urgency >= 4:
#         return [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(2, 4)]
#     else:
#         return [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(3, 6)]

# def get_time_of_day_range(time_of_day):
#     if time_of_day == "Morning":
#         return ("06:00", "11:59")
#     elif time_of_day == "Afternoon":
#         return ("12:00", "16:59")
#     elif time_of_day == "Evening":
#         return ("17:00", "20:59")
#     elif time_of_day == "Night":
#         return ("21:00", "23:59")
#     return ("00:00", "23:59")

# def slot_matcher(query, time_of_day="Any"):
#     logging.info(f"SlotMatcher input: {query}, Time of Day: {time_of_day}")
#     if isinstance(query, str):
#         try:
#             query = json.loads(query)
#         except json.JSONDecodeError as e:
#             logging.error(f"Invalid JSON input: {str(e)}")
#             return {"error": "Invalid JSON input"}
#     if isinstance(query, list) and query:
#         query = query[0]
    
#     if not isinstance(query, dict):
#         logging.error(f"Expected dictionary, got {type(query)}: {query}")
#         return {"error": "Invalid query format: Expected dictionary"}
    
#     specialization = query.get("specialization")
#     preferred_date = query.get("date")
#     is_telehealth = query.get("is_telehealth")
#     gender = query.get("gender")
#     location = query.get("location")
#     is_insurance = query.get("is_insurance")
#     urgency = parse_urgency(query.get("urgency", "Medium (5/10)"))
    
#     pincode = get_location_pincode(location) if location else None
#     current_time = datetime.now()
#     dates_to_try = [preferred_date] if preferred_date else get_date_range(urgency)
#     insurance_values = [True, False] if is_insurance is None else [is_insurance]
#     telehealth_values = [True, False] if is_telehealth is None else [is_telehealth]
#     time_start, time_end = get_time_of_day_range(time_of_day)
    
#     results = []
#     for date in dates_to_try:
#         for ins in insurance_values:
#             for th in telehealth_values:
#                 sql = """
#                 SELECT s.slot_id, s.dr_id, d."Name", d.specialisation, s.date, s.start_time, 
#                        b.branch_name, b.branch_address, b.pincode, b.branch_id, s.is_telehealth, b.is_insurance
#                 FROM slots s
#                 JOIN doctors d ON s.dr_id = d.dr_id
#                 JOIN branches b ON s.branch_id = b.branch_id
#                 WHERE s.status = 'Available'
#                 AND s.date = %s
#                 AND s.start_time BETWEEN %s AND %s
#                 """
#                 params = [date, time_start, time_end]
                
#                 if date == current_time.strftime("%Y-%m-%d"):
#                     sql += " AND s.start_time > %s"
#                     params.append(buffer_time)
                
#                 if specialization:
#                     sql += " AND d.specialisation ILIKE %s"
#                     params.append(specialization)
                
#                 if gender and gender != "Any":
#                     sql += " AND d.gender ILIKE %s"
#                     params.append(gender)
                
#                 if pincode:
#                     sql += " AND b.pincode = %s"
#                     params.append(str(pincode))
                
#                 if is_insurance is not None:
#                     sql += " AND b.is_insurance = %s"
#                     params.append(ins)
                
#                 if is_telehealth is not None:
#                     sql += " AND s.is_telehealth = %s"
#                     params.append(th)
                
#                 sql += " ORDER BY s.start_time LIMIT 3"
                
#                 logging.info(f"SQL Query: {sql}")
#                 logging.debug(f"Params: {params}")
                
#                 try:
#                     with get_db_connection() as conn:
#                         with conn.cursor() as cur:
#                             cur.execute(sql, params)
#                             result = cur.fetchall()
#                             logging.info(f"Query Result: {result}")
#                             columns = [desc[0] for desc in cur.description]
#                             result_df = pd.DataFrame(result, columns=columns) if result else pd.DataFrame()
#                 except Exception as e:
#                     logging.error(f"Database error: {str(e)}")
#                     return {"error": f"Database query failed: {str(e)}"}
                
#                 if not result_df.empty:
#                     for _, row in result_df.iterrows():
#                         doctor_name = row['Name'].replace('Dr. ', '')
#                         time_display = row['start_time']
#                         try:
#                             time_obj = datetime.strptime(time_display, '%H:%M')
#                             time_formatted = time_obj.strftime('%I:%M %p').lower()
#                         except ValueError:
#                             time_formatted = time_display
#                         slot_info = {
#                             "slot_id": str(row['slot_id']),
#                             "dr_id": str(row['dr_id']),
#                             "branch_id": str(row['branch_id']),
#                             "appointment": f"Dr. {doctor_name}, {row['specialisation']}, {time_formatted} on {row['date']}",
#                             "date": str(row['date']),
#                             "location": f"{row['branch_address']}, {row['pincode']}",
#                             "type": "In-person" if not row['is_telehealth'] else "Telehealth",
#                             "insurance": str(row['is_insurance']),
#                             "instructions": "Arrive 15 minutes early" if not row['is_telehealth'] else "Check email for Zoom link",
#                             "ehr_update": f"Patient booked for {row['specialisation'].lower()}",
#                             "time_of_day": time_of_day if time_of_day != "Any" else get_time_of_day_category(row['start_time'])
#                         }
#                         results.append(slot_info)
    
#     if results:
#         unique_times = []
#         filtered_results = []
#         for r in results:
#             time = r['appointment'].split(', ')[2].split(' on ')[0]
#             if time not in unique_times:
#                 unique_times.append(time)
#                 filtered_results.append(r)
#                 if len(filtered_results) == 3:
#                     break
#         logging.info(f"Filtered results: {filtered_results}")
#         return filtered_results
#     return {
#         "error": f"No available slots found for {specialization or 'any specialization'} on {dates_to_try[0]}. "
#                  f"Try a different date or time."
#     }

# def get_time_of_day_category(time_str):
#     try:
#         hour = int(time_str.split(':')[0])
#         if 6 <= hour < 12:
#             return "Morning"
#         elif 12 <= hour < 17:
#             return "Afternoon"
#         elif 17 <= hour < 21:
#             return "Evening"
#         else:
#             return "Night"
#     except:
#         return "Any"

# def slot_matcher_wrapper(query, **kwargs):
#     time_of_day = kwargs.get('time_of_day', 'Any')
#     return slot_matcher(query, time_of_day=time_of_day)

# slot_matcher_tool = Tool(
#     name="SlotMatcher",
#     func=slot_matcher_wrapper,
#     description="""
#     Matches up to 3 available doctor slots based on specialization, date, time of day, telehealth, 
#     gender, location, insurance, and urgency. 
#     Input: JSON string or dict with specialization (optional), date (YYYY-MM-DD or null), 
#            time_of_day (Morning/Afternoon/Evening/Night/Any), is_telehealth (true/false/null), 
#            gender (Male/Female/Any), location (string or Any), is_insurance (true/false/null), 
#            urgency (e.g., 'Medium (5/10)').
#     Output: List of up to 3 slot dictionaries or an error message.
#     """
# )


# import psycopg2
# from dotenv import load_dotenv
# import os
# import pandas as pd
# from datetime import datetime, timedelta
# import json
# import re
# from langchain.tools import Tool
# import logging

# load_dotenv()

# # Configure logging
# logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# def get_db_connection():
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

# def get_location_pincode(location):
#     if not location or location == "Any":
#         return None
#     with get_db_connection() as conn:
#         with conn.cursor() as cur:
#             cur.execute("SELECT pincode FROM branches WHERE branch_name ILIKE %s", (f'%{location}%',))
#             result = cur.fetchone()
#             return result[0] if result else None

# def parse_urgency(urgency_str):
#     match = re.search(r'\((\d+)/10\)', urgency_str)
#     return int(match.group(1)) if match else 5

# def get_date_range(urgency):
#     today = datetime.now()
#     if urgency >= 9:
#         return [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(2)]
#     elif urgency >= 7:
#         return [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(1, 3)]
#     elif urgency >= 4:
#         return [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(2, 4)]
#     else:
#         return [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(3, 6)]

# def get_time_of_day_range(time_of_day):
#     if time_of_day == "Morning":
#         return ("06:00", "11:59")
#     elif time_of_day == "Afternoon":
#         return ("12:00", "16:59")
#     elif time_of_day == "Evening":
#         return ("17:00", "20:59")
#     elif time_of_day == "Night":
#         return ("21:00", "23:59")
#     return ("00:00", "23:59")

# def slot_matcher(query, time_of_day="Any"):
#     logging.info(f"SlotMatcher input: {query}, Time of Day: {time_of_day}")
#     if isinstance(query, str):
#         try:
#             query = json.loads(query)
#         except json.JSONDecodeError as e:
#             logging.error(f"Invalid JSON input: {str(e)}")
#             return {"error": "Invalid JSON input"}
#     if isinstance(query, list) and query:
#         query = query[0]
    
#     if not isinstance(query, dict):
#         logging.error(f"Expected dictionary, got {type(query)}: {query}")
#         return {"error": "Invalid query format: Expected dictionary"}
    
#     specialization = query.get("specialization")
#     preferred_date = query.get("date")
#     is_telehealth = query.get("is_telehealth")
#     gender = query.get("gender")
#     location = query.get("location")
#     is_insurance = query.get("is_insurance")
#     urgency = parse_urgency(query.get("urgency", "Medium (5/10)"))
    
#     pincode = get_location_pincode(location) if location else None
#     current_time = datetime.now()
#     dates_to_try = [preferred_date] if preferred_date else get_date_range(urgency)
#     insurance_values = [True, False] if is_insurance is None else [is_insurance]
#     telehealth_values = [True, False] if is_telehealth is None else [is_telehealth]
#     time_start, time_end = get_time_of_day_range(time_of_day)
    
#     results = []
#     for date in dates_to_try:
#         for ins in insurance_values:
#             for th in telehealth_values:
#                 sql = """
#                 SELECT s.slot_id, s.dr_id, d."Name", d.specialisation, s.date, s.start_time, 
#                        b.branch_name, b.branch_address, b.pincode, b.branch_id, s.is_telehealth, b.is_insurance
#                 FROM slots s
#                 JOIN doctors d ON s.dr_id = d.dr_id
#                 JOIN branches b ON s.branch_id = b.branch_id
#                 WHERE s.status = 'Available'
#                 AND s.date = %s
#                 AND s.start_time BETWEEN %s AND %s
#                 """
#                 params = [date, time_start, time_end]
                
#                 if date == current_time.strftime("%Y-%m-%d"):
#                     sql += " AND s.start_time > %s"
#                     params.append(buffer_time)
                
#                 if specialization:
#                     sql += " AND d.specialisation ILIKE %s"
#                     params.append(specialization)
                
#                 if gender and gender != "Any":
#                     sql += " AND d.gender ILIKE %s"
#                     params.append(gender)
                
#                 if pincode:
#                     sql += " AND b.pincode = %s"
#                     params.append(str(pincode))
                
#                 if is_insurance is not None:
#                     sql += " AND b.is_insurance = %s"
#                     params.append(ins)
                
#                 if is_telehealth is not None:
#                     sql += " AND s.is_telehealth = %s"
#                     params.append(th)
                
#                 sql += " ORDER BY s.start_time LIMIT 3"
                
#                 logging.info(f"SQL Query: {sql}")
#                 logging.debug(f"Params: {params}")
                
#                 try:
#                     with get_db_connection() as conn:
#                         with conn.cursor() as cur:
#                             cur.execute(sql, params)
#                             result = cur.fetchall()
#                             logging.info(f"Query Result: {result}")
#                             columns = [desc[0] for desc in cur.description]
#                             result_df = pd.DataFrame(result, columns=columns) if result else pd.DataFrame()
#                 except Exception as e:
#                     logging.error(f"Database error: {str(e)}")
#                     return {"error": f"Database query failed: {str(e)}"}
                
#                 if not result_df.empty:
#                     for _, row in result_df.iterrows():
#                         doctor_name = row['Name'].replace('Dr. ', '')
#                         time_display = row['start_time']
#                         try:
#                             time_obj = datetime.strptime(time_display, '%H:%M')
#                             time_formatted = time_obj.strftime('%I:%M %p').lower()
#                         except ValueError:
#                             time_formatted = time_display
#                         slot_info = {
#                             "slot_id": str(row['slot_id']),
#                             "dr_id": str(row['dr_id']),
#                             "branch_id": str(row['branch_id']),
#                             "appointment": f"Dr. {doctor_name}, {row['specialisation']}, {time_formatted} on {row['date']}",
#                             "date": str(row['date']),
#                             "location": f"{row['branch_address']}, {row['pincode']}",
#                             "type": "In-person" if not row['is_telehealth'] else "Telehealth",
#                             "insurance": str(row['is_insurance']),
#                             "instructions": "Arrive 15 minutes early" if not row['is_telehealth'] else "Check email for Zoom link",
#                             "ehr_update": f"Patient booked for {row['specialisation'].lower()}",
#                             "time_of_day": time_of_day if time_of_day != "Any" else get_time_of_day_category(row['start_time'])
#                         }
#                         results.append(slot_info)
    
#     if results:
#         unique_times = []
#         filtered_results = []
#         for r in results:
#             time = r['appointment'].split(', ')[2].split(' on ')[0]
#             if time not in unique_times:
#                 unique_times.append(time)
#                 filtered_results.append(r)
#                 if len(filtered_results) == 3:
#                     break
#         logging.info(f"Filtered results: {filtered_results}")
#         return filtered_results
#     return {
#         "error": f"No available slots found for {specialization or 'any specialization'} on {dates_to_try[0]}. "
#                  f"Try a different date or time."
#     }

# def get_time_of_day_category(time_str):
#     try:
#         hour = int(time_str.split(':')[0])
#         if 6 <= hour < 12:
#             return "Morning"
#         elif 12 <= hour < 17:
#             return "Afternoon"
#         elif 17 <= hour < 21:
#             return "Evening"
#         else:
#             return "Night"
#     except:
#         return "Any"

# def slot_matcher_wrapper(query, **kwargs):
#     time_of_day = kwargs.get('time_of_day', 'Any')
#     return slot_matcher(query, time_of_day=time_of_day)

# slot_matcher_tool = Tool(
#     name="SlotMatcher",
#     func=slot_matcher_wrapper,
#     description="""
#     Matches up to 3 available doctor slots based on specialization, date, time of day, telehealth, 
#     gender, location, insurance, and urgency. 
#     Input: JSON string or dict with specialization (optional), date (YYYY-MM-DD or null), 
#            time_of_day (Morning/Afternoon/Evening/Night/Any), is_telehealth (true/false/null), 
#            gender (Male/Female/Any), location (string or Any), is_insurance (true/false/null), 
#            urgency (e.g., 'Medium (5/10)').
#     Output: List of up to 3 slot dictionaries or an error message.
#     """
# )


import psycopg2
from dotenv import load_dotenv
import os
import pandas as pd
from datetime import datetime, timedelta
import json
import re
from langchain.tools import Tool
import logging

load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def get_db_connection():
    try:
        return psycopg2.connect(
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD'),
            host=os.getenv('DB_HOST'),
            port=os.getenv('DB_PORT'),
            database=os.getenv('DB_NAME')
        )
    except Exception as e:
        logging.error(f"Database connection failed: {str(e)}")
        raise

def get_location_pincode(location):
    if not location or location == "Any":
        return None
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT pincode FROM branches WHERE branch_name ILIKE %s", (f'%{location}%',))
            result = cur.fetchone()
            return result[0] if result else None

def parse_urgency(urgency_str):
    match = re.search(r'\((\d+)/10\)', urgency_str)
    return int(match.group(1)) if match else 5

def get_date_range(urgency):
    today = datetime.now()
    if urgency >= 9:
        return [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(2)]
    elif urgency >= 7:
        return [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(1, 3)]
    elif urgency >= 4:
        return [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(2, 4)]
    else:
        return [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(3, 6)]

def validate_time(time_str):
    """Validate time in HH:MM format."""
    try:
        datetime.strptime(time_str, '%H:%M')
        return True
    except ValueError:
        return False

def slot_matcher(query, preferred_time=None):
    logging.info(f"SlotMatcher input: {query}, Preferred Time: {preferred_time}")
    if isinstance(query, str):
        try:
            query = json.loads(query)
        except json.JSONDecodeError as e:
            logging.error(f"Invalid JSON input: {str(e)}")
            return {"error": "Invalid JSON input"}
    if isinstance(query, list) and query:
        query = query[0]
    
    if not isinstance(query, dict):
        logging.error(f"Expected dictionary, got {type(query)}: {query}")
        return {"error": "Invalid query format: Expected dictionary"}
    
    specialization = query.get("specialization")
    preferred_date = query.get("date")
    is_telehealth = query.get("is_telehealth")
    gender = query.get("gender")
    location = query.get("location")
    is_insurance = query.get("is_insurance")
    urgency = parse_urgency(query.get("urgency", "Medium (5/10)"))
    
    pincode = get_location_pincode(location) if location else None
    current_time = datetime.now()
    buffer_time = (current_time + timedelta(minutes=30)).strftime("%H:%M")
    dates_to_try = [preferred_date] if preferred_date else get_date_range(urgency)
    insurance_values = [True, False] if is_insurance is None else [is_insurance]
    telehealth_values = [False] if is_telehealth is None else [is_telehealth]
    
    # Validate preferred_time if provided
    time_filter = preferred_time if preferred_time and validate_time(preferred_time) else None
    
    results = []
    for date in dates_to_try:
        for ins in insurance_values:
            for th in telehealth_values:
                sql = """
                SELECT s.slot_id, s.dr_id, d."Name", d.specialisation, s.date, s.start_time, 
                       b.branch_name, b.branch_address, b.pincode, b.branch_id, s.is_telehealth, b.is_insurance
                FROM slots s
                JOIN doctors d ON s.dr_id = d.dr_id
                JOIN branches b ON s.branch_id = b.branch_id
                WHERE s.status = 'Available'
                AND s.date = %s
                """
                params = [date]
                
                # Apply time filter: specific time or after buffer_time for same day
                if date == current_time.strftime("%Y-%m-%d"):
                    sql += " AND s.start_time > %s"
                    params.append(buffer_time)
                if time_filter:
                    sql += " AND s.start_time = %s"
                    params.append(time_filter)
                
                if specialization:
                    sql += " AND d.specialisation ILIKE %s"
                    params.append(specialization)
                
                if gender and gender != "Any":
                    sql += " AND d.gender ILIKE %s"
                    params.append(gender)
                
                if pincode:
                    sql += " AND b.pincode = %s"
                    params.append(str(pincode))
                
                if is_insurance is not None:
                    sql += " AND b.is_insurance = %s"
                    params.append(ins)
                
                if is_telehealth is not None:
                    sql += " AND s.is_telehealth = %s"
                    params.append(th)
                
                sql += " ORDER BY s.start_time LIMIT 3"
                
                logging.info(f"SQL Query: {sql}")
                logging.debug(f"Params: {params}")
                
                try:
                    with get_db_connection() as conn:
                        with conn.cursor() as cur:
                            cur.execute(sql, params)
                            result = cur.fetchall()
                            logging.info(f"Query Result: {result}")
                            columns = [desc[0] for desc in cur.description]
                            result_df = pd.DataFrame(result, columns=columns) if result else pd.DataFrame()
                except Exception as e:
                    logging.error(f"Database error: {str(e)}")
                    return {"error": f"Database query failed: {str(e)}"}
                
                if not result_df.empty:
                    for _, row in result_df.iterrows():
                        doctor_name = row['Name'].replace('Dr. ', '')
                        time_display = row['start_time']
                        try:
                            time_obj = datetime.strptime(time_display, '%H:%M')
                            time_formatted = time_obj.strftime('%I:%M %p').lower()
                        except ValueError:
                            time_formatted = time_display
                        slot_info = {
                            "slot_id": str(row['slot_id']),
                            "dr_id": str(row['dr_id']),
                            "branch_id": str(row['branch_id']),
                            "appointment": f"Dr. {doctor_name}, {row['specialisation']}, {time_formatted} on {row['date']}",
                            "date": str(row['date']),
                            "location": f"{row['branch_address']}, {row['pincode']}",
                            "type": "In-person" if not row['is_telehealth'] else "Telehealth",
                            "insurance": str(row['is_insurance']),
                            "instructions": "Arrive 15 minutes early" if not row['is_telehealth'] else "Check email for Zoom link",
                            "ehr_update": f"Patient booked for {row['specialisation'].lower()}",
                            "time": time_formatted
                        }
                        results.append(slot_info)
    
    if results:
        unique_times = []
        filtered_results = []
        for r in results:
            time = r['appointment'].split(', ')[2].split(' on ')[0]
            if time not in unique_times:
                unique_times.append(time)
                filtered_results.append(r)
                if len(filtered_results) == 3:
                    break
        logging.info(f"Filtered results: {filtered_results}")
        return filtered_results
    return {
        "error": f"No available slots found for {specialization or 'any specialization'} on {dates_to_try[0]}. "
                 f"Try a different date or time."
    }

def slot_matcher_wrapper(query, **kwargs):
    preferred_time = kwargs.get('preferred_time', None)
    return slot_matcher(query, preferred_time=preferred_time)

slot_matcher_tool = Tool(
    name="SlotMatcher",
    func=slot_matcher_wrapper,
    description="""
    Matches up to 3 available doctor slots based on specialization, date, specific time, telehealth, 
    gender, location, insurance, and urgency. 
    Input: JSON string or dict with specialization (optional), date (YYYY-MM-DD or null), 
           preferred_time (HH:MM or null), is_telehealth (true/false/null), 
           gender (Male/Female/Any), location (string or Any), is_insurance (true/false/null), 
           urgency (e.g., 'Medium (5/10)').
    Output: List of up to 3 slot dictionaries or an error message.
    """
)