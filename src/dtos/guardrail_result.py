from pydantic import BaseModel

class GuardrailResult(BaseModel):
    guardrail_pass: bool
    guardrail_result: str
    remarks: dict