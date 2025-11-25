from pydantic import BaseModel

class OutputGuardrailRequest(BaseModel):
    llmResponse: str