from pydantic import BaseModel

class InputGuardrailRequest(BaseModel):
    userQuery: str