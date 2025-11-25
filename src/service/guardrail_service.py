import os
from dotenv import load_dotenv,find_dotenv
from src.guardrails.guardrail_node import LLMGuardrailChecker
from src.dtos.guardrail_result import GuardrailResult

load_dotenv(find_dotenv())

class GuardrailService:
    def __init__(self):
        self.model_str = os.getenv('GUARDRAIL_MODEL')
        self.guardrail_node = LLMGuardrailChecker(model_str=self.model_str,temperature=0)

    async def input_guardrail(self, user_query:str) -> GuardrailResult:
        guardrail = self.guardrail_node.check_input_safety(user_input=user_query)
        return guardrail

    async def output_guardrail(self, llm_output:str)-> GuardrailResult:
        guardrail = self.guardrail_node.check_output_safety(llm_response=llm_output)
        return guardrail