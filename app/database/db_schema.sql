-- -- Drop existing tables (if recreating)
-- DROP TABLE IF EXISTS appointments CASCADE;
-- DROP TABLE IF EXISTS slots CASCADE;
-- DROP TABLE IF EXISTS branches CASCADE;
-- DROP TABLE IF EXISTS doctors CASCADE;

-- Create doctors table
CREATE TABLE doctors (
    dr_id text PRIMARY KEY,
    Name text NOT NULL,
    Specialisation text NOT NULL,
    triage_symptoms text,
    gender text
);

-- Create branches table
CREATE TABLE branches (
    branch_id text PRIMARY KEY,
    branch_name text NOT NULL,
    branch_address text,
    pincode bigint,
    is_insurance boolean,
    telephone_number text
);

-- Create slots table
CREATE TABLE slots (
    slot_id text PRIMARY KEY,
    dr_id text,
    date date,
    start_time text, -- Changed to text to match '09:00'
    status text CHECK (status IN ('Available', 'Booked')),
    is_telehealth boolean,
    branch_id text,
    FOREIGN KEY (dr_id) REFERENCES doctors(dr_id),
    FOREIGN KEY (branch_id) REFERENCES branches(branch_id)
);

-- Create appointments table
CREATE TABLE appointments (
    patient_id text PRIMARY KEY,
    dr_id text,
    branch_id text,
    patient_name text NOT NULL,
    patient_mobile_number text NOT NULL,
    date date,
    time text, -- Changed to text to match '09:00'
    symptoms text NOT NULL,
    slot_id text,
    FOREIGN KEY (dr_id) REFERENCES doctors(dr_id),
    FOREIGN KEY (branch_id) REFERENCES branches(branch_id),
    FOREIGN KEY (slot_id) REFERENCES slots(slot_id)
);

CREATE TABLE cancelled_appointments (
    patient_id VARCHAR(36) PRIMARY KEY,
    branch_id VARCHAR(50),
    patient_name VARCHAR(100),
    patient_mobile_number VARCHAR(15),
    date DATE,
    time VARCHAR(5),
    symptoms TEXT,
    cancellation_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE incomplete_appointments (
    id SERIAL PRIMARY KEY,
    patient_name VARCHAR(255),
    patient_mobile VARCHAR(20),
    symptoms TEXT,
    duration VARCHAR(50),
    history TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- Create indexes
CREATE INDEX idx_slots_date ON slots(date);
CREATE INDEX idx_slots_dr_id ON slots(dr_id);
CREATE INDEX idx_slots_status ON slots(status);
CREATE INDEX idx_slots_branch_id ON slots(branch_id);
CREATE INDEX idx_doctors_specialisation ON doctors(Specialisation);
CREATE INDEX idx_branches_pincode ON branches(pincode);
CREATE INDEX idx_appointments_date ON appointments(date);
CREATE INDEX idx_appointments_dr_id ON appointments(dr_id);