
import os
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv
import logging
from datetime import datetime
import hashlib
import glob
from sqlalchemy import create_engine, text

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data_load.log'),
        logging.StreamHandler()
    ]
)

class DatabaseLoader:
    def __init__(self):
        # Load environment variables
        self.PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
        load_dotenv(os.path.join(self.PROJECT_ROOT, ".env"))
        self.CSV_DIR = os.path.join(self.PROJECT_ROOT, "data")
        
        # Database connection parameters
        self.conn_params = {
            "user": os.getenv('DB_USER'),
            "password": os.getenv('DB_PASSWORD'),
            "host": os.getenv('DB_HOST'),
            "port": os.getenv('DB_PORT'),
            "database": os.getenv('DB_NAME')
        }
        
        # Table definitions matching your schema
        self.table_schemas = {
            "doctors": {
                "columns": [
                    ("dr_id", "text PRIMARY KEY"),
                    ("Name", "text NOT NULL"),
                    ("Specialisation", "text NOT NULL"),
                    ("triage_symptoms", "text"),
                    ("gender", "text")
                ],
                "indexes": [("idx_doctors_specialisation", "Specialisation")]
            },
            "branches": {
                "columns": [
                    ("branch_id", "text PRIMARY KEY"),
                    ("branch_name", "text NOT NULL"),
                    ("branch_address", "text"),
                    ("pincode", "bigint"),
                    ("is_insurance", "boolean"),
                    ("telephone_number", "text")
                ],
                "indexes": [("idx_branches_pincode", "pincode")]
            },
            "slots": {
                "columns": [
                    ("slot_id", "text PRIMARY KEY"),
                    ("dr_id", "text"),
                    ("date", "date"),
                    ("start_time", "text"),
                    ("status", "text CHECK (status IN ('Available', 'Booked'))"),
                    ("is_telehealth", "boolean"),
                    ("branch_id", "text"),
                    ("FOREIGN KEY (dr_id)", "REFERENCES doctors(dr_id)"),
                    ("FOREIGN KEY (branch_id)", "REFERENCES branches(branch_id)")
                ],
                "indexes": [
                    ("idx_slots_date", "date"),
                    ("idx_slots_dr_id", "dr_id"),
                    ("idx_slots_status", "status"),
                    ("idx_slots_branch_id", "branch_id")
                ]
            },
            "appointments": {
                "columns": [
                    ("patient_id", "text PRIMARY KEY"),
                    ("dr_id", "text"),
                    ("branch_id", "text"),
                    ("patient_name", "text NOT NULL"),
                    ("patient_mobile_number", "text NOT NULL"),
                    ("date", "date"),
                    ("time", "text"),
                    ("symptoms", "text NOT NULL"),
                    ("slot_id", "text"),
                    ("FOREIGN KEY (dr_id)", "REFERENCES doctors(dr_id)"),
                    ("FOREIGN KEY (branch_id)", "REFERENCES branches(branch_id)"),
                    ("FOREIGN KEY (slot_id)", "REFERENCES slots(slot_id)")
                ],
                "indexes": [
                    ("idx_appointments_date", "date"),
                    ("idx_appointments_dr_id", "dr_id")
                ]
            },
            "load_tracking": {
                "columns": [
                    ("id", "serial PRIMARY KEY"),
                    ("file_path", "text NOT NULL"),
                    ("row_hash", "text NOT NULL"),
                    ("table_name", "text NOT NULL"),
                    ("processed_at", "timestamp NOT NULL"),
                    ("status", "text NOT NULL")
                ],
                "indexes": [("idx_load_tracking_file", "file_path, row_hash")]
            }
        }
        
        self.conn = None
        self.cur = None

    def connect(self):
        """Establish database connection."""
        try:
            self.conn = psycopg2.connect(**self.conn_params)
            self.cur = self.conn.cursor()
            logging.info("Database connection established.")
        except psycopg2.Error as e:
            logging.error(f"Failed to connect to database: {e}")
            raise

    def close(self):
        """Close database connection."""
        if self.cur:
            self.cur.close()
        if self.conn:
            self.conn.close()
            logging.info("Database connection closed.")

    def table_exists(self, table_name):
        """Check if a table exists in the database."""
        try:
            self.cur.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name=%s
                );
            """, (table_name,))
            return self.cur.fetchone()[0]
        except psycopg2.Error as e:
            logging.error(f"Error checking table existence for {table_name}: {e}")
            return False

    def create_table(self, table_name):
        """Create a table if it doesn't exist."""
        if table_name not in self.table_schemas:
            logging.error(f"Schema not defined for table {table_name}")
            return False

        schema = self.table_schemas[table_name]
        columns = ", ".join(f"{col[0]} {col[1]}" for col in schema["columns"])
        create_query = f"CREATE TABLE IF NOT EXISTS {table_name} ({columns});"

        try:
            self.cur.execute(create_query)
            for index_name, column in schema["indexes"]:
                self.cur.execute(f"CREATE INDEX IF NOT EXISTS {index_name} ON {table_name}({column})")
            self.conn.commit()
            logging.info(f"Table {table_name} created or verified.")
            return True
        except psycopg2.Error as e:
            logging.error(f"Error creating table {table_name}: {e}")
            self.conn.rollback()
            return False

    def get_processed_rows(self, file_path, table_name):
        """Retrieve hashes of already processed rows for a file and table."""
        try:
            self.cur.execute("""
                SELECT row_hash FROM load_tracking 
                WHERE file_path=%s AND table_name=%s AND status='success'
            """, (file_path, table_name))
            return set(row[0] for row in self.cur.fetchall())
        except psycopg2.Error as e:
            logging.error(f"Error fetching processed rows for {file_path}: {e}")
            return set()

    def compute_row_hash(self, row):
        """Compute a unique hash for a row."""
        row_str = "".join(str(val) for val in row.values)
        return hashlib.md5(row_str.encode()).hexdigest()

    def clean_data(self, df, table_name):
        """Clean and validate data based on table schema."""
        if table_name == "branches":
            df['is_insurance'] = df['is_insurance'].map({'Yes': True, 'No': False, True: True, False: False}).fillna(False)
        elif table_name == "slots":
            df['is_telehealth'] = df['is_telehealth'].map({'Yes': True, 'No': False, True: True, False: False}).fillna(False)
            df['date'] = pd.to_datetime(df['date'], errors='coerce').dt.date
            df = df[df['status'].isin(['Available', 'Booked'])]
        # Handle missing values
        df = df.fillna(pd.NA)
        return df

    def load_data(self, table_name, csv_file):
        """Load data from a CSV file into a database table incrementally."""
        try:
            if not os.path.isfile(csv_file):
                logging.error(f"CSV file not found: {csv_file}")
                return False

            # Read CSV
            df = pd.read_csv(csv_file)
            df = self.clean_data(df, table_name)
            logging.info(f"Loaded {len(df)} rows from {csv_file}")

            # Ensure table exists
            if not self.table_exists(table_name):
                if not self.create_table(table_name):
                    return False

            # Get already processed rows
            processed_hashes = self.get_processed_rows(csv_file, table_name)
            new_rows = []
            columns = [col[0] for col in self.table_schemas[table_name]["columns"] if not col[1].startswith("FOREIGN KEY")]

            for _, row in df.iterrows():
                row_dict = row.to_dict()
                row_hash = self.compute_row_hash(row_dict)
                if row_hash not in processed_hashes:
                    new_rows.append([row_dict.get(col) for col in columns])
                    # Log row as processed
                    try:
                        self.cur.execute("""
                            INSERT INTO load_tracking (file_path, row_hash, table_name, processed_at, status)
                            VALUES (%s, %s, %s, %s, %s)
                        """, (csv_file, row_hash, table_name, datetime.now(), 'success'))
                    except psycopg2.Error as e:
                        logging.error(f"Error logging row to load_tracking: {e}")
                        self.conn.rollback()
                        continue

            if new_rows:
                try:
                    execute_values(self.cur, f"""
                        INSERT INTO {table_name} ({', '.join(columns)})
                        VALUES %s
                        ON CONFLICT ({columns[0]}) DO NOTHING
                    """, new_rows)
                    self.conn.commit()
                    logging.info(f"Inserted {len(new_rows)} new rows into {table_name}")
                except psycopg2.Error as e:
                    logging.error(f"Error inserting data into {table_name}: {e}")
                    self.conn.rollback()
                    return False
            else:
                logging.info(f"No new rows to insert into {table_name}")

            return True
        except Exception as e:
            logging.error(f"Error processing {csv_file} for {table_name}: {e}")
            return False

    def process_all_csvs(self):
        """Process all CSV files in the data directory."""
        try:
            self.connect()
            
            # Create load_tracking table
            self.create_table("load_tracking")

            # Map CSV files to tables
            csv_table_map = {
                "doctors.csv": "doctors",
                "branches.csv": "branches",
                "slots.csv": "slots"
            }

            # Process known CSV files
            for csv_name, table_name in csv_table_map.items():
                csv_path = os.path.join(self.CSV_DIR, csv_name)
                if os.path.exists(csv_path):
                    self.load_data(table_name, csv_path)

            # Check for additional CSV files
            for csv_file in glob.glob(os.path.join(self.CSV_DIR, "*.csv")):
                csv_name = os.path.basename(csv_file)
                if csv_name not in csv_table_map:
                    logging.warning(f"Unknown CSV file {csv_name}. Skipping.")
                    # Optionally, implement logic to map new CSVs to tables dynamically
                    # For now, only process known files

            self.conn.commit()
        except Exception as e:
            logging.error(f"Error processing CSV files: {e}")
            self.conn.rollback()
        finally:
            self.close()

def main():
    try:
        loader = DatabaseLoader()
        loader.process_all_csvs()
        logging.info("Data loading completed.")
    except Exception as e:
        logging.error(f"Main execution failed: {e}")

if __name__ == "__main__":
    main()















# import os
# import pandas as pd
# from sqlalchemy import create_engine, text
# from dotenv import load_dotenv
# import psycopg2
# from psycopg2.extras import execute_values

# # Load environment variables
# PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
# load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

# # CSV directory path
# CSV_DIR = os.path.join(PROJECT_ROOT, "data")

# # Check CSV files existence
# for filename in ["doctors.csv", "branches.csv", "slots.csv"]:
#     filepath = os.path.join(CSV_DIR, filename)
#     if not os.path.isfile(filepath):
#         raise FileNotFoundError(f"CSV file not found: {filepath}")

# # Database connection
# conn_params = {
#     "user": os.getenv('DB_USER'),
#     "password": os.getenv('DB_PASSWORD'),
#     "host": os.getenv('DB_HOST'),
#     "port": os.getenv('DB_PORT'),
#     "database": os.getenv('DB_NAME')
# }

# # Load CSV files
# doctors = pd.read_csv(os.path.join(CSV_DIR, "doctors.csv"))
# branches = pd.read_csv(os.path.join(CSV_DIR, "branches.csv"))
# slots = pd.read_csv(os.path.join(CSV_DIR, "slots.csv"))

# # Clean data
# branches['is_insurance'] = branches['is_insurance'].map({'Yes': True, 'No': False})
# slots['is_telehealth'] = slots['is_telehealth'].map({'Yes': True, 'No': False})

# try:
#     # Connect using psycopg2
#     conn = psycopg2.connect(**conn_params)
#     cur = conn.cursor()

#     # Check if tables exist before inserting data
#     def table_exists(cursor, table_name):
#         cursor.execute("""
#             SELECT EXISTS (
#                 SELECT FROM information_schema.tables 
#                 WHERE table_name=%s
#             );
#         """, (table_name,))
#         return cursor.fetchone()[0]

#     # Insert data only if table exists
#     try:
#         if table_exists(cur, "branches"):
#             branches_data = [
#                 (row['branch_id'], row['branch_name'], row['branch_address'], row['pincode'], row['is_insurance'], row['telephone_number'])
#                 for _, row in branches.iterrows()
#             ]
#             execute_values(cur, """
#                 INSERT INTO branches (branch_id, branch_name, branch_address, pincode, is_insurance, telephone_number)
#                 VALUES %s
#                 ON CONFLICT (branch_id) DO NOTHING
#             """, branches_data)
#             print(f"Inserted {len(branches_data)} branches")
#         else:
#             print("Table 'branches' does not exist. Skipping branches data insert.")

#         if table_exists(cur, "doctors"):
#             doctors_data = [
#                 (row['dr_id'], row['Name'], row['Specialisation'], row['triage_symptoms'], row['gender'])
#                 for _, row in doctors.iterrows()
#             ]
#             execute_values(cur, """
#                 INSERT INTO doctors (dr_id, "Name", Specialisation, triage_symptoms, gender)
#                 VALUES %s
#                 ON CONFLICT (dr_id) DO NOTHING
#             """, doctors_data)
#             print(f"Inserted {len(doctors_data)} doctors")
#         else:
#             print("Table 'doctors' does not exist. Skipping doctors data insert.")

#         if table_exists(cur, "slots"):
#             slots_data = [
#                 (row['slot_id'], row['dr_id'], row['date'], row['start_time'], row['status'], row['is_telehealth'], row['branch_id'])
#                 for _, row in slots.iterrows()
#             ]
#             execute_values(cur, """
#                 INSERT INTO slots (slot_id, dr_id, date, start_time, status, is_telehealth, branch_id)
#                 VALUES %s
#                 ON CONFLICT (slot_id) DO NOTHING
#             """, slots_data)
#             print(f"Inserted {len(slots_data)} slots")
#         else:
#             print("Table 'slots' does not exist. Skipping slots data insert.")

#         conn.commit()
#     except Exception as insert_err:
#         print(f"Error inserting data: {insert_err}")
#         conn.rollback()
#     # cur.execute("DROP TABLE IF EXISTS appointments CASCADE")
#     # cur.execute("DROP TABLE IF EXISTS slots CASCADE")
#     # cur.execute("DROP TABLE IF EXISTS branches CASCADE")
#     # cur.execute("DROP TABLE IF EXISTS doctors CASCADE")

#     # Create tables
#     cur.execute("""
#         CREATE TABLE doctors (
#             dr_id text PRIMARY KEY,
#             "Name" text NOT NULL,
#             Specialisation text NOT NULL,
#             triage_symptoms text,
#             gender text
#         );
#     """)
#     cur.execute("""
#         CREATE TABLE branches (
#             branch_id text PRIMARY KEY,
#             branch_name text NOT NULL,
#             branch_address text,
#             pincode bigint,
#             is_insurance boolean,
#             telephone_number text
#         );
#     """)
#     cur.execute("""
#         CREATE TABLE slots (
#             slot_id text PRIMARY KEY,
#             dr_id text,
#             date date,
#             start_time text,
#             status text CHECK (status IN ('Available', 'Booked')),
#             is_telehealth boolean,
#             branch_id text,
#             FOREIGN KEY (dr_id) REFERENCES doctors(dr_id),
#             FOREIGN KEY (branch_id) REFERENCES branches(branch_id)
#         );
#     """)
#     cur.execute("""
#         CREATE TABLE appointments (
#             patient_id text PRIMARY KEY,
#             dr_id text,
#             branch_id text,
#             patient_name text NOT NULL,
#             patient_mobile_number text NOT NULL,
#             date date,
#             time text,
#             symptoms text NOT NULL,
#             slot_id text,
#             FOREIGN KEY (dr_id) REFERENCES doctors(dr_id),
#             FOREIGN KEY (branch_id) REFERENCES branches(branch_id),
#             FOREIGN KEY (slot_id) REFERENCES slots(slot_id)
#         );
#     """)

#     # Insert branches
#     branches_data = [
#         (row['branch_id'], row['branch_name'], row['branch_address'], row['pincode'], row['is_insurance'], row['telephone_number'])
#         for _, row in branches.iterrows()
#     ]
#     execute_values(cur, """
#         INSERT INTO branches (branch_id, branch_name, branch_address, pincode, is_insurance, telephone_number)
#         VALUES %s
#     """, branches_data)
#     print(f"Inserted {len(branches_data)} branches")

#     # Insert doctors
#     doctors_data = [
#         (row['dr_id'], row['Name'], row['Specialisation'], row['triage_symptoms'], row['gender'])
#         for _, row in doctors.iterrows()
#     ]
#     execute_values(cur, """
#         INSERT INTO doctors (dr_id, "Name", Specialisation, triage_symptoms, gender)
#         VALUES %s
#     """, doctors_data)
#     print(f"Inserted {len(doctors_data)} doctors")

#     # Insert slots
#     slots_data = [
#         (row['slot_id'], row['dr_id'], row['date'], row['start_time'], row['status'], row['is_telehealth'], row['branch_id'])
#         for _, row in slots.iterrows()
#     ]
#     execute_values(cur, """
#         INSERT INTO slots (slot_id, dr_id, date, start_time, status, is_telehealth, branch_id)
#         VALUES %s
#     """, slots_data)
#     print(f"Inserted {len(slots_data)} slots")

#     # Create indexes
#     cur.execute("CREATE INDEX idx_slots_date ON slots(date)")
#     cur.execute("CREATE INDEX idx_slots_dr_id ON slots(dr_id)")
#     cur.execute("CREATE INDEX idx_slots_status ON slots(status)")
#     cur.execute("CREATE INDEX idx_slots_branch_id ON slots(branch_id)")
#     cur.execute("CREATE INDEX idx_doctors_specialisation ON doctors(Specialisation)")
#     cur.execute("CREATE INDEX idx_branches_pincode ON branches(pincode)")
#     cur.execute("CREATE INDEX idx_appointments_date ON appointments(date)")
#     cur.execute("CREATE INDEX idx_appointments_dr_id ON appointments(dr_id)")

#     # Commit
#     conn.commit()
#     print("Data loaded successfully.")
# except Exception as e:
#     print(f"Error loading data: {str(e)}")
#     if 'conn' in locals():
#         conn.rollback()
# finally:
#     if 'cur' in locals():
#         cur.close()
#     if 'conn' in locals():
#         conn.close()