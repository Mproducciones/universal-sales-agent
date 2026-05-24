"""
Universal Sales Agent - API HTTP
FastAPI app con endpoints de chat y webhook de WhatsApp
"""

import os
import hmac
import hashlib
import logging
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, HTTPException, Request, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, PlainTextResponse
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

from core.agent import UniversalSalesAgent
from core.conversation_manager import ConversationManager

logger = logging.getLogger("app")

# ------------------------------------------------------------------
# Estado global del agente (se inicializa una vez al arrancar)
# ------------------------------------------------------------------

agent: Optional[UniversalSalesAgent] = None
conv_manager: Optional[ConversationManager] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global agent, conv_manager
    try:
        agent = UniversalSalesAgent(config_path="config/")
        conv_manager = ConversationManager()
        logger.info("Agente inicializado correctamente")
    except Exception as e:
        logger.error("Error inicializando agente: %s", e)
        raise
    yield


# ------------------------------------------------------------------
# App
# ------------------------------------------------------------------

app = FastAPI(
    title="Universal Sales Agent API",
    description="Agente de ventas IA configurable para cualquier negocio",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("ALLOWED_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ------------------------------------------------------------------
# Schemas
# ------------------------------------------------------------------

class ChatRequest(BaseModel):
    message: str
    customer_id: str = "anonymous"
    metadata: dict = {}


class ChatResponse(BaseModel):
    text: str
    intent: str
    agent_name: str
    timestamp: str
    suggestions: list[str]
    requires_follow_up: bool
    escalation_needed: bool


class WebhookVerifyParams(BaseModel):
    hub_mode: str
    hub_verify_token: str
    hub_challenge: str


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def _verify_twilio_signature(request_url: str, post_data: dict, signature: str) -> bool:
    """Verifica firma HMAC de Twilio para seguridad del webhook."""
    auth_token = os.getenv("TWILIO_AUTH_TOKEN", "")
    if not auth_token:
        return True  # Sin token configurado, aceptar (solo en dev)

    from twilio.request_validator import RequestValidator
    validator = RequestValidator(auth_token)
    return validator.validate(request_url, post_data, signature)


def get_agent() -> UniversalSalesAgent:
    if agent is None:
        raise HTTPException(status_code=503, detail="Agente no inicializado")
    return agent


# ------------------------------------------------------------------
# Endpoints
# ------------------------------------------------------------------

@app.get("/", tags=["health"])
async def root():
    """Health check y estado del agente."""
    if agent is None:
        return {"status": "starting"}
    biz = agent.get_business_info()
    return {
        "status": "ok",
        "business": biz.get("name", "Tu Empresa"),
        "agent": agent.get_agent_info().get("name", "Alex"),
        "llm_active": bool(agent._groq_client or agent._openai_client),
    }


@app.get("/health", tags=["health"])
async def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse, tags=["chat"])
async def chat(request: ChatRequest, ag: UniversalSalesAgent = Depends(get_agent)):
    """
    Endpoint principal de chat.
    Recibe un mensaje y retorna la respuesta del agente.
    """
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="El mensaje no puede estar vacío")

    try:
        response = ag.process_message(
            message=request.message.strip(),
            customer_id=request.customer_id,
        )

        # Persistir en ConversationManager si está disponible
        if conv_manager:
            try:
                conv_manager.add_message(
                    customer_id=request.customer_id,
                    message=request.message,
                    sender="user",
                    intent=response.get("intent"),
                    metadata=request.metadata,
                )
                conv_manager.add_message(
                    customer_id=request.customer_id,
                    message=response["text"],
                    sender="agent",
                    intent=response.get("intent"),
                )
            except Exception as e:
                logger.warning("Error persistiendo conversación: %s", e)

        return ChatResponse(**response)

    except Exception as e:
        logger.error("Error procesando mensaje: %s", e)
        raise HTTPException(status_code=500, detail="Error interno del agente")


@app.get("/webhook/whatsapp", tags=["whatsapp"])
async def whatsapp_verify(
    hub_mode: str = None,
    hub_verify_token: str = None,
    hub_challenge: str = None,
):
    """Verificación del webhook de WhatsApp/Meta."""
    verify_token = os.getenv("WHATSAPP_VERIFY_TOKEN", "")
    if hub_mode == "subscribe" and hub_verify_token == verify_token:
        return PlainTextResponse(content=hub_challenge)
    raise HTTPException(status_code=403, detail="Token de verificación inválido")


@app.post("/webhook/whatsapp", tags=["whatsapp"])
async def whatsapp_webhook(
    request: Request,
    ag: UniversalSalesAgent = Depends(get_agent),
    x_twilio_signature: Optional[str] = Header(None),
):
    """
    Webhook para mensajes de WhatsApp vía Twilio.
    Recibe mensajes y responde usando el agente.
    """
    form_data = dict(await request.form())
    body = form_data.get("Body", "").strip()
    from_number = form_data.get("From", "anonymous")
    customer_id = from_number.replace("whatsapp:", "").replace("+", "")

    if not body:
        return PlainTextResponse(content="", status_code=200)

    try:
        response = ag.process_message(message=body, customer_id=customer_id)
        response_text = response["text"]

        # Enviar respuesta por Twilio si está configurado
        account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        from_whatsapp = os.getenv("TWILIO_WHATSAPP_NUMBER")

        if account_sid and auth_token and from_whatsapp:
            try:
                from twilio.rest import Client
                client = Client(account_sid, auth_token)
                client.messages.create(
                    body=response_text,
                    from_=f"whatsapp:{from_whatsapp}",
                    to=from_number,
                )
            except Exception as e:
                logger.error("Error enviando mensaje Twilio: %s", e)

        # Respuesta TwiML para Twilio (fallback si no usa send directo)
        twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Message>{response_text}</Message>
</Response>"""
        return PlainTextResponse(content=twiml, media_type="application/xml")

    except Exception as e:
        logger.error("Error en webhook WhatsApp: %s", e)
        return PlainTextResponse(content="", status_code=200)


@app.get("/stats", tags=["analytics"])
async def stats(ag: UniversalSalesAgent = Depends(get_agent)):
    """Estadísticas del agente."""
    return ag.get_business_stats()


@app.get("/config", tags=["config"])
async def config_info(ag: UniversalSalesAgent = Depends(get_agent)):
    """Información pública del negocio (sin datos sensibles)."""
    biz = ag.get_business_info()
    return {
        "business_name": biz.get("name"),
        "industry": biz.get("industry"),
        "is_open": ag.is_business_open(),
        "agent_name": ag.get_agent_info().get("name"),
        "contact": {
            "phone": biz.get("contact", {}).get("phone"),
            "website": biz.get("contact", {}).get("website"),
        },
    }


# ------------------------------------------------------------------
# Entry point local
# ------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", 8000)),
        reload=os.getenv("ENV", "production") == "development",
    )
