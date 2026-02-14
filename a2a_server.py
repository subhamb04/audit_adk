import asyncio
import os
import json
from fastapi import FastAPI, UploadFile, File, Form, Depends
from google.genai import types

from models.vo import VendorAuditRequest, VendorAuditResponse
from agent import AuditAIAgent  # import your class

app = FastAPI(title="Audit AI A2A Endpoint")

# Initialize agent once at startup
audit_agent = AuditAIAgent()

UPLOAD_DIR = "./uploaded_files"
os.makedirs(UPLOAD_DIR, exist_ok=True)


def parse_form(
    user_id: str = Form(...),
    session_id: str = Form(...),
    message: str | None = Form(None)
) -> VendorAuditRequest:
    return VendorAuditRequest(
        user_id=user_id,
        session_id=session_id,
        message=message
    )

# -------- A2A Invoke Endpoint --------
@app.post("/a2a/invoke", response_model=VendorAuditResponse)
async def invoke_agent(
    request: VendorAuditRequest = Depends(parse_form),
    file: UploadFile = File(None)
):

    file_location = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_location, "wb") as f:
        f.write(await file.read())
    
    await audit_agent.ensure_session(
        request.user_id,
        request.session_id
    )
    if not request.message or not request.message.strip():
        request.message = f"Audit the '{file.filename}' file"
    
    content = types.Content(
        role="user",
        parts=[types.Part(text=request.message)]
    )

    event_stream = audit_agent.runner.run_async(
        user_id=request.user_id,
        session_id=request.session_id,
        new_message=content
    )

    final_response = None

    async for event in event_stream:
        if event.is_final_response():
            if event.content and event.content.parts:
                final_response = event.content.parts[0].text

    parsed_output = None
    try:
        parsed_output = json.loads(final_response) if final_response else {}
    except:
        parsed_output = final_response

    return VendorAuditResponse(
        status="success",
        file_processed=file.filename,
        session_id=request.session_id,
        result=parsed_output
    )