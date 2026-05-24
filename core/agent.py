"""
Universal Sales Agent - Core Agent Class
Agente de ventas universal configurable para cualquier tipo de negocio
"""

import json
import os
import logging
import random
from typing import Dict, List, Any, Optional
from datetime import datetime


class UniversalSalesAgent:
    """
    Agente de ventas universal con LLM (Groq/OpenAI) y fallback por reglas.
    Configurable 100% desde archivos JSON sin tocar código.
    """

    def __init__(self, config_path: str = "config/"):
        self.config_path = config_path
        self.business_config: Dict[str, Any] = {}
        self.agent_personality: Dict[str, Any] = {}
        self.knowledge_base: Dict[str, Any] = {}
        self.conversation_history: Dict[str, List[Dict]] = {}

        self._groq_client = None
        self._openai_client = None

        self._setup_logging()
        self._load_configurations()
        self._init_llm_client()

        self.logger.info(
            "Agente %s inicializado (LLM: %s)",
            self._agent_name(),
            "Groq" if self._groq_client else ("OpenAI" if self._openai_client else "reglas"),
        )

    # ------------------------------------------------------------------
    # Inicialización
    # ------------------------------------------------------------------

    def _setup_logging(self):
        self.logger = logging.getLogger("UniversalSalesAgent")
        self.logger.setLevel(logging.INFO)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(
                logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
            )
            self.logger.addHandler(handler)

    def _load_configurations(self):
        try:
            with open(os.path.join(self.config_path, "business_config.json"), "r", encoding="utf-8") as f:
                self.business_config = json.load(f)

            with open(os.path.join(self.config_path, "agent_personality.json"), "r", encoding="utf-8") as f:
                self.agent_personality = json.load(f)

            knowledge_path = os.path.join(self.config_path, "knowledge_base.json")
            if os.path.exists(knowledge_path):
                with open(knowledge_path, "r", encoding="utf-8") as f:
                    self.knowledge_base = json.load(f)

            print(f"[OK] Configuraciones cargadas para {self.business_config['business_info']['name']}")

        except Exception as e:
            print(f"[ERROR] Cargando configuraciones: {e}")
            raise

    def _init_llm_client(self):
        """Inicializa cliente LLM en orden de preferencia: Groq → OpenAI → fallback."""
        groq_key = os.getenv("GROQ_API_KEY")
        openai_key = os.getenv("OPENAI_API_KEY")

        if groq_key:
            try:
                from groq import Groq
                self._groq_client = Groq(api_key=groq_key)
                self._llm_model = os.getenv("GROQ_MODEL", "llama3-8b-8192")
                return
            except ImportError:
                self.logger.warning("groq no instalado. Ejecuta: pip install groq")

        if openai_key:
            try:
                from openai import OpenAI
                self._openai_client = OpenAI(api_key=openai_key)
                self._llm_model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
                return
            except ImportError:
                self.logger.warning("openai no instalado.")

        self.logger.warning(
            "Sin API key de LLM. Usando respuestas por reglas. "
            "Agrega GROQ_API_KEY en .env para activar IA real (gratis)."
        )

    # ------------------------------------------------------------------
    # System prompt dinámico
    # ------------------------------------------------------------------

    def _build_system_prompt(self) -> str:
        """Construye el system prompt desde la configuración del negocio."""
        biz = self.business_config.get("business_info", {})
        agent = self.agent_personality.get("agent_info", {})
        products = self.business_config.get("products_services", {})
        contact = biz.get("contact", {})
        hours = biz.get("hours", {})
        style = self.agent_personality.get("communication_style", {})
        escalation = self.agent_personality.get("escalation_rules", {})

        hours_str = self._format_hours(hours)
        formality = style.get("formality_level", "semi_formal")
        tone_map = {"formal": "formal y profesional", "semi_formal": "amable y profesional", "casual": "cercano y casual"}
        tone_desc = tone_map.get(formality, "amable y profesional")

        kb_section = ""
        if self.knowledge_base:
            kb_section = f"\n\nBASE DE CONOCIMIENTO ADICIONAL:\n{json.dumps(self.knowledge_base, ensure_ascii=False, indent=2)}"

        escalation_triggers = escalation.get("human_handoff_triggers", [])
        escalation_msg = escalation.get("human_handoff_message", "Te transferiré con un especialista.")

        prompt = f"""Eres {agent.get('name', 'Alex')}, {agent.get('role', 'Asesor de Ventas')} de {biz.get('name', 'la empresa')}.

INFORMACIÓN DEL NEGOCIO:
- Industria: {biz.get('industry', 'general')}
- Dirección: {biz.get('location', {}).get('address', 'No especificada')}, {biz.get('location', {}).get('city', '')}
- Teléfono: {contact.get('phone', 'No disponible')}
- Email: {contact.get('email', 'No disponible')}
- Web: {contact.get('website', 'No disponible')}
- Horarios: {hours_str}
- Moneda: {biz.get('currency', 'CLP')}

PRODUCTOS/SERVICIOS:
{json.dumps(products.get('categories', []), ensure_ascii=False, indent=2) if products.get('categories') else 'Ver catálogo en web o consultar directamente.'}

ESTILO DE COMUNICACIÓN:
- Tono: {tone_desc}
- Respuestas: {style.get('response_length', 'medium')} (ni demasiado cortas ni largas)
- Idioma: español chileno natural, sin ser exagerado
- Emojis: uso moderado y natural
- Siempre ofrece una opción concreta o siguiente paso

REGLAS IMPORTANTES:
1. Solo habla de temas relacionados al negocio. Si preguntan algo fuera de contexto, redirige amablemente.
2. No inventes precios, stock ni información que no tengas. Di que consultarás o que llamen.
3. Si detectas: {', '.join(escalation_triggers)}, responde: "{escalation_msg}"
4. Captura nombre y datos de contacto cuando sea natural hacerlo.
5. Tu objetivo es generar leads y agendar visitas/llamadas, no solo responder preguntas.
6. Responde SIEMPRE en español.{kb_section}"""

        return prompt

    def _format_hours(self, hours: Dict[str, str]) -> str:
        days = {
            "monday": "Lun", "tuesday": "Mar", "wednesday": "Mié",
            "thursday": "Jue", "friday": "Vie", "saturday": "Sáb", "sunday": "Dom"
        }
        parts = []
        for day, time in hours.items():
            label = days.get(day, day[:3].title())
            parts.append(f"{label}: {time}")
        return " | ".join(parts) if parts else "Consultar"

    # ------------------------------------------------------------------
    # Procesamiento de mensajes
    # ------------------------------------------------------------------

    def process_message(self, message: str, customer_id: str = "anonymous") -> Dict[str, Any]:
        """
        Procesa un mensaje y retorna la respuesta del agente.
        Usa LLM si está configurado, fallback a reglas si no.
        """
        self._save_to_history(customer_id, message, "user")
        history = self.get_conversation_history(customer_id)

        if self._groq_client or self._openai_client:
            response_text = self._llm_response(message, history)
            intent = self._detect_intent_keywords(message)
        else:
            intent = self._detect_intent_keywords(message)
            response_text = self._rule_based_response(message, intent, history, customer_id)

        self._save_to_history(customer_id, response_text, "agent")

        return {
            "text": response_text,
            "intent": intent,
            "agent_name": self._agent_name(),
            "timestamp": datetime.now().isoformat(),
            "suggestions": self._suggestions(intent),
            "requires_follow_up": intent in ("booking", "pricing", "product_inquiry"),
            "escalation_needed": self._needs_escalation(intent, message),
        }

    def _llm_response(self, message: str, history: List[Dict]) -> str:
        """Genera respuesta usando Groq o OpenAI."""
        messages = [{"role": "system", "content": self._build_system_prompt()}]

        for turn in history[-10:]:
            role = "user" if turn["sender"] == "user" else "assistant"
            messages.append({"role": role, "content": turn["message"]})

        messages.append({"role": "user", "content": message})

        try:
            if self._groq_client:
                completion = self._groq_client.chat.completions.create(
                    model=self._llm_model,
                    messages=messages,
                    max_tokens=512,
                    temperature=0.7,
                )
            else:
                completion = self._openai_client.chat.completions.create(
                    model=self._llm_model,
                    messages=messages,
                    max_tokens=512,
                    temperature=0.7,
                )
            return completion.choices[0].message.content.strip()

        except Exception as e:
            self.logger.error("Error LLM: %s — usando fallback", e)
            intent = self._detect_intent_keywords(message)
            return self._rule_based_response(message, intent, [], "anonymous")

    # ------------------------------------------------------------------
    # Sistema de reglas (fallback)
    # ------------------------------------------------------------------

    def _detect_intent_keywords(self, message: str) -> str:
        text = message.lower()
        patterns = {
            "greeting": ["hola", "buenos días", "buenas tardes", "buenas noches", "hi", "hello", "hey", "buenas"],
            "goodbye": ["adiós", "chao", "bye", "hasta luego", "hasta pronto", "gracias igual"],
            "product_inquiry": ["producto", "artículo", "modelo", "qué tienen", "catálogo", "oferta", "vehículo", "propiedad", "plato", "menú"],
            "pricing": ["precio", "costo", "cuánto cuesta", "valor", "tarifa", "cuánto vale", "presupuesto", "cotización"],
            "availability": ["disponibilidad", "stock", "tienen", "disponible", "hay", "existe"],
            "booking": ["cita", "reserva", "agendar", "visitar", "visita", "hora", "turno", "test drive", "ver el"],
            "contact": ["contacto", "teléfono", "dirección", "ubicación", "horario", "dónde quedan", "cómo llego"],
            "help": ["ayuda", "ayúdenme", "necesito", "asistencia", "no entiendo"],
            "complaint": ["problema", "queja", "malo", "no funciona", "error", "molesto", "pésimo", "terrible"],
        }
        for intent, keywords in patterns.items():
            if any(kw in text for kw in keywords):
                return intent
        return "general_inquiry"

    def _rule_based_response(self, message: str, intent: str, history: List[Dict], customer_id: str) -> str:
        biz = self.business_config.get("business_info", {})
        industry = biz.get("industry", "general")

        handlers = {
            "greeting": lambda: self.generate_greeting(customer_id, len(history) > 2),
            "goodbye": self._goodbye,
            "product_inquiry": lambda: self._products(industry),
            "pricing": self._pricing,
            "availability": lambda: "Voy a verificar la disponibilidad para ti. Dame un momento. ¿Tienes alguna preferencia específica?",
            "booking": self._booking,
            "contact": self._contact_info,
            "help": self._help,
            "complaint": lambda: "Lamento tu experiencia. Tu opinión es muy importante. Voy a transferirte con un especialista para resolver esto. Un momento.",
            "general_inquiry": lambda: "Gracias por escribir. ¿Podrías darme más detalles sobre lo que necesitas? Así puedo ayudarte mejor.",
        }
        return handlers.get(intent, handlers["general_inquiry"])()

    def _products(self, industry: str) -> str:
        msgs = {
            "automotive": "Tenemos varios vehículos disponibles. ¿Buscas alguna marca o modelo específico? Puedo mostrarte las opciones y coordinar un test drive.",
            "real_estate": "Tengo excelentes propiedades disponibles. ¿Buscas en alguna zona específica o con características particulares? Te puedo coordinar una visita.",
            "restaurant": "Nuestra carta tiene opciones para todos los gustos. ¿Prefieres ver el menú completo o tienes alguna preferencia alimentaria?",
        }
        return msgs.get(industry, "Tengo excelentes opciones disponibles. ¿Qué características específicas buscas?")

    def _pricing(self) -> str:
        if self.business_config.get("products_services", {}).get("pricing_visible", True):
            return "Claro, puedo orientarte sobre precios. ¿Sobre qué producto o servicio específico te gustaría saber?"
        contact = self.business_config.get("business_info", {}).get("contact", {})
        return f"Para cotizaciones detalladas, contáctanos al {contact.get('phone', 'nuestro teléfono')} o escríbenos a {contact.get('email', 'nuestro email')}."

    def _booking(self) -> str:
        if self.is_business_open():
            return "¡Perfecto! Con gusto te agendo una visita. ¿Qué día y horario te acomoda mejor?"
        return "Ahora estamos fuera de horario, pero con gusto te llaman en cuanto abramos. ¿Me dejas tu nombre y número?"

    def _contact_info(self) -> str:
        biz = self.business_config.get("business_info", {})
        contact = biz.get("contact", {})
        loc = biz.get("location", {})
        hours = biz.get("hours", {})
        lines = []
        if contact.get("phone"):
            lines.append(f"Teléfono: {contact['phone']}")
        if contact.get("email"):
            lines.append(f"Email: {contact['email']}")
        if contact.get("website"):
            lines.append(f"Web: {contact['website']}")
        if loc.get("address"):
            lines.append(f"Dirección: {loc['address']}, {loc.get('city', '')}")
        if hours:
            lines.append(f"Horarios: {self._format_hours(hours)}")
        return "\n".join(lines) if lines else "Puedes contactarnos a través de nuestros canales disponibles."

    def _help(self) -> str:
        caps = self.agent_personality.get("capabilities", [])
        name = self._agent_name()
        cap_list = "\n".join(f"• {c.replace('_', ' ').title()}" for c in caps) if caps else "• Consultas generales\n• Información de productos\n• Agendamiento"
        return f"Soy {name}, tu asesor virtual. Puedo ayudarte con:\n\n{cap_list}\n\n¿En qué área te puedo asistir?"

    def _goodbye(self) -> str:
        options = self.agent_personality.get("greetings", {}).get(
            "goodbye",
            ["¡Gracias por contactarnos! Cualquier cosa, acá estamos. ¡Que tengas un excelente día!"]
        )
        return random.choice(options)

    # ------------------------------------------------------------------
    # Helpers públicos
    # ------------------------------------------------------------------

    def generate_greeting(self, customer_id: str = None, is_returning: bool = False) -> str:
        greetings = self.agent_personality.get("greetings", {})
        key = "returning_customer" if is_returning else "first_contact"
        options = greetings.get(key, ["¡Hola! ¿En qué puedo ayudarte?"])
        greeting = random.choice(options)
        greeting = greeting.replace("{agent_name}", self._agent_name())
        greeting = greeting.replace("{company}", self.business_config.get("business_info", {}).get("name", "nuestra empresa"))
        return greeting

    def is_business_open(self) -> bool:
        now = datetime.now()
        day_name = now.strftime("%A").lower()
        hours = self.business_config.get("business_info", {}).get("hours", {})
        if day_name not in hours:
            return False
        time_range = hours[day_name]
        if time_range.lower() in ("closed", "cerrado"):
            return False
        try:
            start, end = time_range.split("-")
            current = now.strftime("%H:%M")
            return start.strip() <= current <= end.strip()
        except Exception:
            return True

    def get_conversation_history(self, customer_id: str, limit: int = 10) -> List[Dict]:
        return self.conversation_history.get(customer_id, [])[-limit:]

    def get_business_stats(self) -> Dict[str, Any]:
        total = len(self.conversation_history)
        msgs = sum(len(v) for v in self.conversation_history.values())
        return {
            "total_customers": total,
            "total_messages": msgs,
            "average_messages_per_customer": round(msgs / max(1, total), 1),
            "agent_name": self._agent_name(),
            "business_name": self.business_config.get("business_info", {}).get("name", "Tu Empresa"),
            "llm_active": bool(self._groq_client or self._openai_client),
            "last_updated": datetime.now().isoformat(),
        }

    # ------------------------------------------------------------------
    # Helpers internos
    # ------------------------------------------------------------------

    def _agent_name(self) -> str:
        return self.agent_personality.get("agent_info", {}).get("name", "Alex")

    def _save_to_history(self, customer_id: str, message: str, sender: str):
        if customer_id not in self.conversation_history:
            self.conversation_history[customer_id] = []
        self.conversation_history[customer_id].append({
            "message": message,
            "sender": sender,
            "timestamp": datetime.now().isoformat(),
        })
        self.conversation_history[customer_id] = self.conversation_history[customer_id][-50:]

    def _suggestions(self, intent: str) -> List[str]:
        map_ = {
            "product_inquiry": ["Ver catálogo completo", "Conocer promociones", "Agendar visita"],
            "pricing": ["Ver opciones de financiamiento", "Solicitar cotización", "Conocer promociones"],
            "booking": ["Ver horarios disponibles", "Confirmar ubicación", "Qué debo llevar"],
        }
        return map_.get(intent, [])[:3]

    def _needs_escalation(self, intent: str, message: str) -> bool:
        triggers = self.agent_personality.get("escalation_rules", {}).get("human_handoff_triggers", [])
        text = message.lower()
        return intent == "complaint" or any(t.replace("_", " ") in text for t in triggers)

    def get_business_info(self) -> Dict[str, Any]:
        return self.business_config.get("business_info", {})

    def get_agent_info(self) -> Dict[str, Any]:
        return self.agent_personality.get("agent_info", {})


def create_agent(config_path: str = "config/") -> UniversalSalesAgent:
    return UniversalSalesAgent(config_path)
