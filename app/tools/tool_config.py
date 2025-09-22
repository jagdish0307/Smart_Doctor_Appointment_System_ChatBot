from app.tools.symptom_analyzer import symptom_analyzer_tool
from app.tools.slot_matcher import slot_matcher_tool
from app.tools.notification_generator import notification_generator_tool
from app.tools.appointment_manager import appointment_manager
from app.tools.cancellation_manager import cancellation_manager_by_slot
from langchain.tools import Tool

appointment_manager_tool = Tool(
    name="AppointmentManager",
    func=appointment_manager,
    description="Books an appointment with slot_id, dr_id, branch_id, patient_name, patient_mobile_number, date, time, symptoms."
)

cancellation_manager_tool = Tool(
    name="CancellationManagerBySlot",
    func=cancellation_manager_by_slot,
    description="Cancels an appointment using slot_id."
)

tools = [
    symptom_analyzer_tool,
    slot_matcher_tool,
    notification_generator_tool,
    appointment_manager_tool,
    cancellation_manager_tool
]