from fastapi import FastAPI
from contextlib import asynccontextmanager
from src.controller.guardrail_controller import router as guardrail_router
from src.connector.eureka_connector import get_eureka_manager
from dotenv import find_dotenv, load_dotenv
import os
import uvicorn
import logging
from pathlib import Path

load_dotenv(find_dotenv())
logger = logging.getLogger(__name__)


def load_banner() -> str:
    banner_path = Path(__file__).parent / "banner.txt"
    try:
        return banner_path.read_text()
    except FileNotFoundError:
        return "AI Guardrail Node Service - Starting..."


@asynccontextmanager
async def lifespan(app: FastAPI):
    print(load_banner())
    logger.info("Starting up...")
    logger.info("Registering Eureka...")
    eureka_manager = get_eureka_manager()
    await eureka_manager.ensure_initialized()
    yield
    eureka_manager.stop()
    logger.info("Shutting down...")

app = FastAPI(
    lifespan=lifespan,
    title="AI Guardrail Node",
    description="AI Guardrail Node API",
    version="0.1.0"
)

app.include_router(router=guardrail_router)

if __name__ == "__main__":
    uvicorn.run(
        app,
        host='0.0.0.0',
        port=int(os.getenv('PORT'))
    )
