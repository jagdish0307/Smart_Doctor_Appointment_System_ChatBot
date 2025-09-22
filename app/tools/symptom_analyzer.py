# from langchain.tools import Tool
# from langchain_core.prompts import ChatPromptTemplate
# from langchain_core.output_parsers import JsonOutputParser
# from langchain_core.runnables import RunnableSequence
# import json
# import re
# from app.config.llm_config import llm

# def normalize_symptoms(symptoms):
#     """Normalize symptom input for consistency."""
#     symptoms = symptoms.strip().lower()
#     # Remove common prefixes/suffixes
#     symptoms = re.sub(r'^(i am suffering from|i have|feeling)\s+', '', symptoms)
#     # Map common variations
#     symptom_map = {
#         'vomiting': 'vomiting',
#         'throwing up': 'vomiting',
#         'nausea': 'nausea',
#         'stomach pain': 'abdominal pain',
#         'ear pain': 'ear pain',
#         'ear ache': 'ear pain'
#     }
#     for key, value in symptom_map.items():
#         if key in symptoms:
#             return value
#     return symptoms

# def symptom_analyzer(query):
#     # Handle query as dict or JSON string
#     if isinstance(query, str):
#         try:
#             query = json.loads(query)
#         except json.JSONDecodeError:
#             return {"error": "Invalid query format"}
    
#     symptoms = normalize_symptoms(query.get("symptoms", "unknown"))
#     duration = query.get("duration", "none").strip().lower()
#     history = query.get("history", "none").strip().lower()
    
#     # Define prompt with enhanced specialization mapping
#     prompt = ChatPromptTemplate.from_template("""
#         You are a medical triage assistant. Analyze the following patient information:
#         - Symptoms: {symptoms}
#         - Duration: {duration}
#         - Medical History: {history}
        
#         **Instructions**:
#         - Return **only a valid JSON object** with these exact fields:
#           - urgency: String (e.g., "High (9/10)", "Moderate (5/10)", "Low (3/10)")
#           - specialization: String (e.g., "Neurology", "Cardiology", "General Medicine")
#           - recommendation: String (e.g., "Seek immediate care")
#           - rationale: String (e.g., "Headache requires evaluation")
#           - alert: String (e.g., "Prepare for potential neurological case")
#           - guidance: String (e.g., "Call 911 if symptoms worsen")
#         - Use the following symptom-to-specialization mappings:
#           - Chest pain, shortness of breath: Cardiology
#           - Headache, seizure, dizziness: Neurology
#           - Fever, cough, loss of taste: Infectious Disease
#           - Anxiety, depression: Psychiatry
#           - Pregnancy, menstrual issues: Gynecology
#           - Ear pain, hearing loss: Otolaryngology
#           - Abdominal pain, vomiting, nausea: Gastroenterology
#           - Joint pain, swelling: Rheumatology
#           - Unknown or unclear symptoms: General Medicine
#         - Urgency guidelines:
#           - Life-threatening (e.g., chest pain, severe shortness of breath): High (9/10)
#           - Concerning (e.g., vomiting, ear pain, fever, anxiety): Moderate (5/10)
#           - Non-urgent (e.g., minor cough, vague symptoms): Low (3/10)
#         - If no doctor is available, set recommendation to "Seek immediate care".
#         - Do **not** include text, explanations, or Markdown.
        
#         Example:
#         {{"urgency": "Moderate (5/10)", "specialization": "Neurology", "recommendation": "Seek immediate care", "rationale": "Headache requires evaluation", "alert": "Prepare for potential neurological case", "guidance": "Call 911 if symptoms worsen"}}
        
#         Analyze and respond with JSON only.
#         Symptoms: {symptoms}, Duration: {duration}, History: {history}
#     """)
    
#     # Define parser
#     parser = JsonOutputParser()
    
#     # Create runnable chain
#     chain = RunnableSequence(prompt | llm | parser)
    
#     try:
#         # Run chain
#         result = chain.invoke({"symptoms": symptoms, "duration": duration, "history": history})
#         return result
#     except Exception as e:
#         # Fallback: Extract JSON-like data
#         response_content = str(e) if not hasattr(e, 'content') else e.content
#         text = response_content
        
#         # Regex to extract fields
#         urgency_match = re.search(r'(?:urgency score|urgency)\s*(?:is|of)?\s*(\d+)|high|moderate|low', text, re.IGNORECASE)
#         spec_match = re.search(r'(?:specialization|specialist)\s*(?:is|for)?\s*([A-Za-z\s]+)', text, re.IGNORECASE)
#         guidance_match = re.search(r'(?:seek|consult|monitor|stay|call)[^\.]+', text, re.IGNORECASE)
        
#         urgency = "Moderate (5/10)" if urgency_match and int(urgency_match.group(1)) > 7 else "Low (3/10)"
#         specialization = spec_match.group(1).strip() if spec_match else "General Medicine"
#         guidance = (guidance_match.group(0).strip() + ".") if guidance_match else "Consult a doctor."
        
#         return {
#             "urgency": urgency,
#             "specialization": specialization,
#             "recommendation": "Seek immediate care",
#             "rationale": f"Symptoms ({symptoms}) require {specialization.lower()} evaluation.",
#             "alert": f"Prepare for potential {specialization.lower()} case.",
#             "guidance": guidance
#         }

# symptom_analyzer_tool = Tool(
#     name="SymptomAnalyzer",
#     func=symptom_analyzer,
#     description="Analyzes patient symptoms to determine urgency and recommended specialization."
# )












from langchain.tools import Tool
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.runnables import RunnableSequence
import json
import re
from app.config.llm_config import llm

def symptom_analyzer(query):
    # Handle query as dict or JSON string
    if isinstance(query, str):
        try:
            query = json.loads(query)
        except json.JSONDecodeError:
            return {"error": "Invalid query format"}
    
    symptoms = query.get("symptoms", "unknown")
    duration = query.get("duration", "unknown")
    history = query.get("history", "none")
    
    # Define prompt
    prompt = ChatPromptTemplate.from_template("""
        You are a medical triage assistant. Analyze the following patient information:
        - Symptoms: {symptoms}
        - Duration: {duration}
        - Medical History: {history}
        
        **Instructions**:
        - Return **only a valid JSON object** with these exact fields:
          - urgency: String (e.g., "High (9/10)", "Moderate (5/10)")
          - specialization: String (e.g., "Neurology", "Cardiology")
          - recommendation: String (e.g., "Seek immediate care")
          - rationale: String (e.g., "Headache requires evaluation")
          - alert: String (e.g., "Prepare for potential neurological case")
          - guidance: String (e.g., "Call 911 if symptoms worsen")
        - Do **not** include text, explanations, or Markdown (e.g., ```json).
        - If unable to provide a recommendation (e.g., no doctor available), set recommendation to "Seek immediate care".
        
        Example:
        {{"urgency": "Moderate (5/10)", "specialization": "Neurology", "recommendation": "Seek immediate care", "rationale": "Headache requires evaluation", "alert": "Prepare for potential neurological case", "guidance": "Call 911 if symptoms worsen"}}
        
        Analyze and respond with JSON only.
        Symptoms: {symptoms}, Duration: {duration}, History: {history}
    """)
    
    # Define parser
    parser = JsonOutputParser()
    
    # Create runnable chain
    chain = RunnableSequence(prompt | llm | parser)
    
    try:
        # Run chain
        result = chain.invoke({"symptoms": symptoms, "duration": duration, "history": history})
        return result
    except Exception as e:
        # Fallback: Extract JSON-like data from text response
        response_content = str(e) if not hasattr(e, 'content') else e.content
        text = response_content
        
        # Regex to extract fields from text
        urgency_match = re.search(r'(?:urgency score|urgency)\s*(?:is|of)?\s*(\d+)|high|moderate|low', text, re.IGNORECASE)
        spec_match = re.search(r'(?:specialization|specialist)\s*(?:is|for)?\s*([A-Za-z\s]+)', text, re.IGNORECASE)
        guidance_match = re.search(r'(?:seek|consult|monitor|stay|call)[^\.]+', text, re.IGNORECASE)
        
        urgency = "High (9/10)" if urgency_match and int(urgency_match.group(1)) > 7 else "Moderate (5/10)"
        specialization = spec_match.group(1).strip() if spec_match else "General Medicine"
        guidance = (guidance_match.group(0).strip() + ".") if guidance_match else "Consult a doctor."
        
        return {
            "urgency": urgency,
            "specialization": specialization,
            "recommendation": "Seek immediate care",
            "rationale": f"Symptoms ({symptoms}) require {specialization.lower()} evaluation.",
            "alert": f"Prepare for potential {specialization.lower()} case.",
            "guidance": guidance
        }

symptom_analyzer_tool = Tool(
    name="SymptomAnalyzer",
    func=symptom_analyzer,
    description="Analyzes patient symptoms to determine urgency and recommended specialization."
)
