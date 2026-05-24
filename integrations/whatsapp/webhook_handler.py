"""
Integración WhatsApp vía Twilio
Manejo de mensajes entrantes y salientes
"""

import os
import logging
from typing import Optional

logger = logging.getLogger("whatsapp")


class WhatsAppHandler:
    """
    Gestiona mensajes de WhatsApp Business a través de Twilio.
    Configuración en .env — sin tocar este código.
    """

    def __init__(self):
        self.account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        self.auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        self.from_number = os.getenv("TWILIO_WHATSAPP_NUMBER", "+14155238886")
        self._client = None

        if self.account_sid and self.auth_token:
            try:
                from twilio.rest import Client
                self._client = Client(self.account_sid, self.auth_token)
                logger.info("Twilio WhatsApp inicializado (%s)", self.from_number)
            except ImportError:
                logger.warning("twilio no instalado. Ejecuta: pip install twilio")
        else:
            logger.warning("Sin credenciales Twilio. WhatsApp en modo simulación.")

    @property
    def is_configured(self) -> bool:
        return self._client is not None

    def send_message(self, to: str, body: str) -> Optional[str]:
        """
        Envía un mensaje de WhatsApp.

        Args:
            to: Número de destino (con o sin prefijo whatsapp:)
            body: Texto del mensaje

        Returns:
            SID del mensaje Twilio o None si falla
        """
        if not self._client:
            logger.info("[SIMULACIÓN WhatsApp] → %s: %s", to, body)
            return None

        to_formatted = to if to.startswith("whatsapp:") else f"whatsapp:{to}"
        from_formatted = (
            self.from_number
            if self.from_number.startswith("whatsapp:")
            else f"whatsapp:{self.from_number}"
        )

        try:
            msg = self._client.messages.create(
                body=body,
                from_=from_formatted,
                to=to_formatted,
            )
            logger.info("Mensaje enviado a %s — SID: %s", to, msg.sid)
            return msg.sid
        except Exception as e:
            logger.error("Error enviando mensaje WhatsApp a %s: %s", to, e)
            return None

    def parse_incoming(self, form_data: dict) -> dict:
        """
        Parsea los datos del webhook de Twilio/WhatsApp.

        Args:
            form_data: Datos del formulario del webhook

        Returns:
            Diccionario normalizado con los campos relevantes
        """
        from_number = form_data.get("From", "")
        customer_id = from_number.replace("whatsapp:", "").replace("+", "").strip()

        return {
            "customer_id": customer_id,
            "from_number": from_number,
            "to_number": form_data.get("To", ""),
            "body": form_data.get("Body", "").strip(),
            "num_media": int(form_data.get("NumMedia", 0)),
            "media_url": form_data.get("MediaUrl0"),
            "media_type": form_data.get("MediaContentType0"),
            "message_sid": form_data.get("MessageSid", ""),
            "profile_name": form_data.get("ProfileName", ""),
        }

    def build_twiml_response(self, message: str) -> str:
        """Genera respuesta TwiML para Twilio."""
        escaped = message.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        return f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Message>{escaped}</Message>
</Response>"""
