import warnings
from langchain.agents import initialize_agent, AgentType
from langchain_core.runnables import RunnableLambda
from app.tools.tool_config import tools
from app.config.llm_config import llm
import json
import logging

# Suppress LangChainDeprecationWarning
warnings.filterwarnings("ignore", category=UserWarning, module="langchain.agents")

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def create_react_agent():
    def run_agent(input_data):
        try:
            if isinstance(input_data, str):
                input_dict = json.loads(input_data)
            elif isinstance(input_data, dict):
                input_dict = input_data
            else:
                input_dict = {"input": str(input_data)}

            input_str = input_dict.get("input", input_data if isinstance(input_data, str) else json.dumps(input_data))
            preferred_time = input_dict.get("preferred_time", None)

            input_content = json.loads(input_str) if isinstance(input_str, str) else input_str
            if not isinstance(input_content, dict):
                return {"error": "Invalid input format"}

            tool_name = None
            if "symptoms" in input_content:
                tool_name = "SymptomAnalyzer"
            elif "slot_id" in input_content:
                tool_name = "CancellationManagerBySlot"
            elif "specialization" in input_content:
                tool_name = "SlotMatcher"
            elif "appointment" in input_content:
                tool_name = "NotificationGenerator"
            elif "patient_name" in input_content and "slot_id" in input_content:
                tool_name = "AppointmentManager"
            else:
                return {"error": "Unable to determine appropriate tool"}

            for tool in tools:
                if tool.name == tool_name:
                    if tool_name == "SlotMatcher":
                        result = tool.func(input_str, preferred_time=preferred_time)
                    else:
                        result = tool.func(input_str)
                    if result is None:
                        return {"error": f"{tool_name} returned None"}
                    return result

            return {"error": f"Tool {tool_name} not found"}
        except Exception as e:
            logging.error(f"Agent error: {str(e)}")
            return {"error": f"Agent error: {str(e)}"}

    agent = initialize_agent(
        tools,
        llm,
        agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
        verbose=True,
        handle_parsing_errors=True
    )

    def agent_wrapper(input_data):
        try:
            return run_agent(input_data)
        except Exception as e:
            logging.error(f"Agent wrapper error: {str(e)}")
            return {"error": f"Agent execution failed: {str(e)}"}

    return RunnableLambda(agent_wrapper)