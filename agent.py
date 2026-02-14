import asyncio
from google.adk.agents import Agent, SequentialAgent, LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from dotenv import load_dotenv
from google.adk.models.lite_llm import LiteLlm
from models.compliance_model import ComplianceReport
import json


from tools import extract_text_from_pdf, read_soc, calculate_risk

load_dotenv()

class AuditAIAgent:
    def __init__(self):
        self.app_name = "audit_ai"  
        self.model = LiteLlm(model="groq/llama-3.3-70b-versatile")
        # Define the Agent's personality and instructions
        self.document_agent = Agent(
            name="DocumentAgent",
            description="Extracts text from vendor PDF documents.",
            model=self.model,
            tools=[extract_text_from_pdf],
            instruction="""
            Use the extract_text_from_pdf tool to extract document text.
            Extract the file name from the user prompt. if the extension .pdf is already added, no need to add so.
            Otherwise add the .pdf extension to the file name.
            Send only the file name with extension as argument to the tool and anothing else.
            Return extracted text.
            """,
            output_key="extracted_text"
        )

        self.compliance_agent = Agent(
            name="ComplianceAgent",
            description="Evaluates SOC2 compliance.",
            model=self.model,
            tools=[read_soc],
            instruction=f"""
            You are an enterprise compliance auditor.
            Use the read_soc tool to understand the rools of SOC file
            Evaluate the document's extracted_text against the SOC2 controls.
            Return the result only in structured json format based on the following schema:
            {json.dumps(ComplianceReport.model_json_schema(), indent=2)} 
            """,
            output_key="compliance_json",
            output_schema=ComplianceReport
        )

        self.risk_agent = Agent(
            name="RiskAgent",
            description="Calculates enterprise risk score.",
            model=self.model,
            tools=[calculate_risk],
            instruction=f"""
            You are an expert in calculating risk based on SOC compliance.
            Use the calculate_risk tool.
            Use the result from the compliance evaluation phase as input (compliance_json).
            Return the score from your calculation and the conclusion of your analysis as:
            {{"score" : int (calculated score), 
              "level" : str (risk level)
              "conclusion" : str (Your conclusion whether to permit this vendor or not)}}
            """,
            input_schema=ComplianceReport
        )

        self.audit_workflow = SequentialAgent(
            name="AuditWorkflow",
            description="Use this ONLY when the user wants to perform a full vendor audit, risk assessment, or process a SOC2 report.",
            sub_agents=[self.document_agent, self.compliance_agent, self.risk_agent],
        )
        
        self.chat_agent = Agent(
            name="ChatAgent",
            model=self.model,
            description="Use this for general questions, greetings, explaining compliance terms, or small talk.",
            instruction="You are a helpful compliance assistant. Answer questions clearly and professionally. Take help of the history from session."
        )

        # --- The Manager Agent (The Router) ---
        self.manager = LlmAgent(
            name="ManagerAgent",
            model=self.model,
            description="Responsible for routing user requests to the correct specialist.",
            sub_agents=[self.audit_workflow, self.chat_agent],
            instruction="""
            Analyze the user's request:
            - If they mention auditing a specific file, vendor, or PDF, route to 'AuditWorkflow'.
            - If they are greeting you, asking definitions, or chatting, route to 'ChatAgent'.
            """
        )

        # Use InMemorySessionService to keep track of the chat history
        self.session_service = InMemorySessionService()
        
        # Create the Runner to connect the agent with the session storage
        self.runner = Runner(
            agent=self.manager,
            app_name=self.app_name,
            session_service=self.session_service
        )

    async def ensure_session(self, user_id, session_id):
        existing = await self.session_service.get_session(
            app_name=self.app_name,
            user_id=user_id,
            session_id=session_id
        )

        if not existing:
            await self.session_service.create_session(
                app_name=self.app_name,
                user_id=user_id,
                session_id=session_id
            )

    # This is used only to run the agent locally
    async def chat(self, user_id: str, session_id: str):
        await self.ensure_session(user_id, session_id)
        print(f"--- Chat Started (User: {user_id}, Session: {session_id}) ---")
        print("Type 'exit' to quit.\n")
        
        while True:
            # Take dynamic input from the terminal
            user_input = input("You: ")
            if user_input.lower() in ["exit", "quit", "bye"]:
                print("Agent: Goodbye!")
                break
            content = types.Content(role='user', parts=[types.Part(text=user_input)])

            # The runner automatically retrieves history from session_service 
            # based on the session_id provided.
            event_stream = self.runner.run_async(
                user_id=user_id,
                session_id=session_id,
                new_message=content
            )
            
            async for event in event_stream:
                # In ADK, we look for the final response event
                if event.is_final_response():
                    # Extract text from the content parts
                    if event.content and event.content.parts:
                        print(f"Agent: {event.content.parts[0].text}\n")
                

# --- Execution ---
if __name__ == "__main__":
    # Create the instance
    my_bot = AuditAIAgent()
    
    # Run the async chat loop
    # We use a static session_id so it "remembers" the current thread
    asyncio.run(my_bot.chat(user_id="user_001", session_id="daily_chat_1"))