from pydantic import BaseModel
from typing import Union, Dict, Any, Optional

class VendorAuditRequest(BaseModel):
    user_id: str
    session_id: str
    message: Optional[str] = None

class VendorAuditResponse(BaseModel):
    status: str
    file_processed: str
    session_id: str
    result: Union[Dict[str, Any], str]