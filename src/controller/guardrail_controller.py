from fastapi import APIRouter, status, Depends
import os
from dotenv import find_dotenv, load_dotenv
from src.service.guardrail_service import GuardrailService
from src.dtos.base_response import BaseResponse
from src.dtos.input_guardrail_request import InputGuardrailRequest
from src.dtos.output_guardrail_request import OutputGuardrailRequest

load_dotenv(find_dotenv())


def get_guardrail_service() -> GuardrailService:
    return GuardrailService()


router = APIRouter(
    prefix=f"{os.getenv('API_PREFIX')}/guardrail", tags=['guardrail'])


@router.get('/health', status_code=status.HTTP_200_OK, response_model=BaseResponse)
async def health():
    return BaseResponse(status_code=status.HTTP_200_OK, message='Guardrail Service is health.')


@router.post('/user-input-guardrail', status_code=status.HTTP_200_OK, response_model=BaseResponse)
async def user_input_guardrail(
    request: InputGuardrailRequest,
    guardrail_service: GuardrailService = Depends(get_guardrail_service)
):
    guardrail = await guardrail_service.input_guardrail(user_query=request.userQuery)
    return BaseResponse(status_code=status.HTTP_200_OK, message='Input Guardrail check complete.', data=guardrail.model_dump())


@router.post('/llm-response-guardrail', status_code=status.HTTP_200_OK, response_model=BaseResponse)
async def llm_response_guardrail(
    request: OutputGuardrailRequest,
    guardrail_service: GuardrailService = Depends(get_guardrail_service)
):
    guardrail = await guardrail_service.output_guardrail(
        llm_output=request.llmResponse)
    return BaseResponse(status_code=status.HTTP_200_OK, message='Output Guardrail check complete.', data=guardrail.model_dump())
