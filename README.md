# Universal Sales Agent

**Agente de ventas con inteligencia artificial, configurable sin código, para PYMEs latinoamericanas.**

Cualquier negocio puede tener un vendedor IA que atiende por WhatsApp y web las 24 horas, en español chileno natural, por una fracción del costo de un vendedor humano.

---

## El problema

Las PYMEs de Chile y LATAM pierden ventas fuera del horario laboral. Un vendedor humano cuesta $500.000+ CLP/mes, trabaja 8 horas y no escala. El 73% de las consultas que llegan por WhatsApp en horario inhábil no reciben respuesta oportuna — esa venta se va a la competencia.

Las soluciones de chatbot existentes son genéricas, en inglés, o requieren programadores para configurar. No existe en Chile una solución de agente de ventas IA diseñada para la PYME local.

## La solución

Un agente de IA que el dueño del negocio configura en 10 minutos, sin programar nada:

- Responde consultas 24/7 por **WhatsApp** y **chat web** en español chileno natural
- Conoce los productos, precios y horarios del negocio
- Agenda visitas, captura leads y escala a humano cuando corresponde
- Se adapta a cualquier industria: automotriz, inmobiliaria, restaurante, clínica

---

## Demo rápido

```bash
git clone https://github.com/TU_USUARIO/universal-sales-agent
cd universal-sales-agent
pip install -r requirements.txt
cp .env.example .env          # agrega tu GROQ_API_KEY (gratis en console.groq.com)
python demo.py                # chat interactivo en terminal
```

O levanta la API completa:

```bash
uvicorn app:app --reload
# API disponible en http://localhost:8000
# Docs en http://localhost:8000/docs
```

---

## Arquitectura

```
universal-sales-agent/
├── core/
│   ├── agent.py               # Motor del agente — LLM + fallback por reglas
│   └── conversation_manager.py # Persistencia y analytics de conversaciones
├── integrations/
│   └── whatsapp/
│       └── webhook_handler.py  # Integración Twilio/WhatsApp Business
├── config/
│   ├── business_config.json    # Configuración del negocio
│   └── agent_personality.json  # Personalidad y estilo del agente
├── templates/
│   ├── automotive/             # Template concesionaria
│   ├── real_estate/            # Template inmobiliaria
│   └── restaurant/             # Template restaurante
├── ui/
│   └── setup_wizard.py         # Wizard de configuración sin código
├── app.py                      # API FastAPI (chat + webhook WhatsApp)
├── demo.py                     # Demo interactivo en terminal
└── render.yaml                 # Deploy gratuito en Render.com
```

### Stack tecnológico

| Capa | Tecnología | Costo |
|------|-----------|-------|
| LLM | Groq (Llama 3-8b-8192) | Gratis hasta 100k tokens/día |
| API | FastAPI + Uvicorn | Open source |
| WhatsApp | Twilio | Trial gratis $15 USD |
| Base de datos | Supabase PostgreSQL | Gratis hasta 500MB |
| Deploy backend | Render.com | Gratis |
| Deploy frontend | Vercel | Gratis |

**Costo total para los primeros 50 clientes: $0/mes**

---

## Configuración sin código

El agente se configura completamente desde `config/business_config.json`. No hay que tocar código:

```json
{
  "business_info": {
    "name": "Automotora del Sur",
    "industry": "automotive",
    "contact": { "phone": "+56 9 1234 5678", "whatsapp": "+56912345678" },
    "hours": { "monday": "09:00-19:00", "saturday": "10:00-14:00" },
    "currency": "CLP",
    "timezone": "America/Santiago"
  }
}
```

O usa el wizard interactivo:

```bash
python main.py   # opción 4 → reconfigura desde cero
```

### Industrias con template listo

| Industria | Template | Características |
|-----------|---------|----------------|
| Automotriz | `templates/automotive/` | Test drive, financiamiento, Transbank |
| Inmobiliaria | `templates/real_estate/` | Tour virtual, hipoteca, visitas |
| Restaurante | `templates/restaurant/` | Delivery, reservas, menú del día |
| Clínica | *(próximamente)* | Agendamiento médico, seguros |

---

## API REST

Una vez levantado `app.py`, tienes disponible:

```
POST /chat              → envía un mensaje, recibe respuesta del agente
POST /webhook/whatsapp  → webhook de Twilio para WhatsApp
GET  /config            → info pública del negocio
GET  /stats             → métricas de conversaciones
GET  /health            → health check
GET  /docs              → documentación interactiva (Swagger)
```

Ejemplo de uso:

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hola, quiero ver un Toyota Corolla", "customer_id": "cliente_001"}'
```

Respuesta:

```json
{
  "text": "Hola! Tenemos varias opciones de Toyota disponibles. ¿Buscas un Corolla nuevo o seminuevo? Puedo coordinar un test drive para que lo conozcas en persona.",
  "intent": "product_inquiry",
  "agent_name": "Sofía",
  "suggestions": ["Ver catálogo completo", "Agendar test drive", "Cotizar financiamiento"],
  "requires_follow_up": true,
  "escalation_needed": false
}
```

---

## Modelo de negocio

**SaaS B2B mensual en pesos chilenos**

| Plan | Precio | Incluye |
|------|--------|---------|
| Básico | $19.990/mes | 1 agente, 300 conversaciones/mes |
| Negocio | $49.990/mes | 1 agente ilimitado + WhatsApp |
| Pro | $99.990/mes | 3 agentes + WhatsApp + Google Sheets |
| Configuración | $89.990 único | Setup + personalización + capacitación |

**Mercado objetivo:** 5.000.000+ PYMEs en Chile · 30.000.000+ en LATAM

---

## Deploy en producción (gratis)

### Backend en Render.com

```bash
# 1. Sube el código a GitHub
# 2. Entra a render.com → New Web Service → conecta tu repo
# 3. Render detecta render.yaml automáticamente
# 4. Agrega las variables de entorno del .env.example
# 5. Deploy automático en cada push a main
```

### Variables de entorno necesarias

```env
GROQ_API_KEY=          # console.groq.com — gratis
TWILIO_ACCOUNT_SID=    # twilio.com — trial gratis
TWILIO_AUTH_TOKEN=
TWILIO_WHATSAPP_NUMBER=+14155238886
```

---

## Variables de entorno

Copia `.env.example` como `.env` y completa:

```bash
cp .env.example .env
```

Ver `.env.example` para la lista completa con instrucciones.

---

## Roadmap

- [x] Agente CLI con configuración JSON
- [x] Integración LLM (Groq/OpenAI) con system prompt dinámico
- [x] API REST FastAPI con webhook WhatsApp
- [x] Templates automotriz, inmobiliaria, restaurante
- [x] Setup wizard sin código
- [x] Deploy config (Render.com)
- [ ] Dashboard web para clientes
- [ ] Widget JS embeddable (1 línea de código)
- [ ] Integración Google Sheets (inventario en tiempo real)
- [ ] Template clínica/consultorio
- [ ] Cobros integrados (Flow.cl para Chile)
- [ ] Multi-tenant (múltiples negocios en una instancia)

---

## Licencia

MIT — libre para uso comercial y modificación.

---

*Construido en Chile para PYMEs latinoamericanas.*
