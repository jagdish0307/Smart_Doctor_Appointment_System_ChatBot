from langchain_core.runnables import RunnableLambda
from app.tools.symptom_analyzer import symptom_analyzer_tool

def create_triage_agent():
    # Define a simple runnable that invokes the symptom analyzer tool
    agent = RunnableLambda(
        lambda input: symptom_analyzer_tool.func(input)
    )
    return agent