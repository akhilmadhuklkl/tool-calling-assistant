"""FastAPI application entry point."""

from fastapi import FastAPI

from app.api import whatsapp_router


app = FastAPI(title="Multi-Channel AI Assistant")
app.include_router(whatsapp_router)
