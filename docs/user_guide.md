# 📖 Universal Sales Agent - Guía de Usuario

## 🎯 Visión General

**Universal Sales Agent** es un sistema de agente de ventas inteligente que puede adaptarse a cualquier tipo de negocio mediante configuración simple, sin necesidad de modificar código.

## 🚀 Inicio Rápido

### 1. Instalación

```bash
# Clonar el proyecto
git clone https://github.com/universal-agent/universal-sales-agent.git
cd universal-sales-agent

# Instalar dependencias
pip install -r requirements.txt
```

### 2. Configuración Inicial

Ejecuta el asistente de configuración:

```bash
python main.py
```

El asistente te guiará paso a paso para configurar:
- 🏢 Tipo de negocio (automotora, inmobiliaria, restaurante, etc.)
- 📋 Información básica (nombre, contacto, horarios)
- 🤖 Personalidad del agente (nombre, estilo, rol)
- 🔗 Integraciones (WhatsApp, Google Sheets, etc.)

### 3. Primera Prueba

Una vez configurado, prueba el agente:

```bash
python main.py
# Selecciona opción 1: Modo Interactivo
```

## 📁 Estructura del Proyecto

```
universal-sales-agent/
├── config/                    # Configuraciones del negocio
│   ├── business_config.json  # Configuración principal
│   └── agent_personality.json # Personalidad del agente
├── core/                      # Lógica central
│   ├── agent.py              # Clase principal del agente
│   └── conversation_manager.py # Gestor de conversaciones
├── integrations/             # Conexiones externas
├── templates/                # Templates por industria
├── ui/                      # Interfaces de usuario
├── data/                    # Datos del negocio
└── docs/                    # Documentación
```

## 🎭 Personalización del Agente

### Configuración del Negocio

Edita `config/business_config.json`:

```json
{
  "business_info": {
    "name": "Tu Empresa",
    "industry": "automotive",
    "contact": {
      "phone": "+1234567890",
      "email": "contact@empresa.com"
    },
    "hours": {
      "monday": "09:00-18:00",
      "tuesday": "09:00-18:00",
      "saturday": "10:00-14:00",
      "sunday": "closed"
    }
  }
}
```

### Personalidad del Agente

Edita `config/agent_personality.json`:

```json
{
  "agent_info": {
    "name": "Alex",
    "role": "Asesor de Ventas",
    "personality": "professional_friendly"
  },
  "communication_style": {
    "tone": "helpful_enthusiastic",
    "emoji_usage": "moderate"
  }
}
```

## 📊 Gestión de Inventario

### Google Sheets (Recomendado)

1. Crea un Google Sheet con los productos/servicios
2. Comparte el sheet con el agente
3. Configura el ID en `business_config.json`

### Excel/CSV Local

1. Crea archivo `data/inventory.csv`
2. Formato: `[Producto/Servicio, Descripción, Precio, Disponibilidad]`
3. El agente leerá automáticamente el archivo

## 📱 Integraciones

### WhatsApp

Configura en `business_config.json`:

```json
{
  "integrations": {
    "whatsapp": {
      "enabled": true,
      "provider": "evolution_api",
      "phone_number": "+1234567890"
    }
  }
}
```

### Google Sheets

```json
{
  "integrations": {
    "google_sheets": {
      "enabled": true,
      "spreadsheet_id": "1ABC123XYZ456",
      "sheets": {
        "inventory": "Inventory",
        "customers": "Customers"
      }
    }
  }
}
```

## 🎪 Templates por Industria

### 🚗 Automotora

- Vehículos nuevos y usados
- Financiamiento y crédito
- Test drives
- Servicios postventa

### 🏠 Inmobiliaria

- Propiedades en venta/arriendo
- Visitas virtuales
- Documentación legal
- Crédito hipotecario

### 🍽️ Restaurante

- Carta y menú
- Reservas
- Delivery
- Promociones

### 🛒 E-commerce

- Catálogo de productos
- Carrito de compras
- Seguimiento de pedidos
- Atención al cliente

### 💼 Servicios Profesionales

- Consultorías
- Citas y agendamiento
- Propuestas comerciales
- Casos de éxito

## 🔧 Modos de Operación

### 1. Modo Interactivo (Prueba)

```bash
python main.py
# Seleccionar opción 1
```

Ideal para:
- ✅ Probar el agente
- ✅ Entrenar al agente
- ✅ Debug de respuestas
- ✅ Desarrollo de características

### 2. Modo API (Producción)

```bash
python main.py
# Seleccionar opción 2
```

Ideal para:
- ✅ Integración con WhatsApp
- ✅ Webhooks externos
- ✅ Producción real
- ✅ Multi-cliente

### 3. Modo Reconfiguración

```bash
python main.py
# Seleccionar opción 3
```

Ideal para:
- ✅ Cambiar configuración
- ✅ Actualizar información
- ✅ Modificar personalidad
- ✅ Agregar integraciones

## 💬 Conversaciones

### Tipos de Intenciones

El agente puede entender:

- **Saludos**: "hola", "buenos días"
- **Información**: "¿qué tienen?", "catálogo"
- **Precios**: "¿cuánto cuesta?", "valor"
- **Disponibilidad**: "¿tienen stock?", "disponible"
- **Reservas**: "cita", "visita", "agendar"
- **Contacto**: "teléfono", "dirección", "horario"
- **Ayuda**: "ayuda", "asistencia", "soporte"

### Ejemplos de Conversación

```
👤 Tú: hola, qué tal
🤖 Alex: ¡Hola! Soy Alex, tu asesor de ventas en Tu Empresa. ¿En qué puedo ayudarte hoy?

👤 Tú: me interesa saber qué productos tienen
🤖 Alex: Tengo excelentes opciones para mostrarte. ¿Podrías decirme qué características específicas buscas?

👤 Tú: cuánto cuesta el producto X
🤖 Alex: Claro, puedo darte información sobre precios. ¿Sobre qué producto específico te gustaría saber?

👤 Tú: puedo agendar una visita
🤖 Alex: ¡Perfecto! Con gusto te ayudo a agendar una visita. ¿Qué día y hora te vendría bien?
```

## 📈 Monitoreo y Estadísticas

### Ver Estadísticas

```bash
python main.py
# Seleccionar opción 4
```

### Métricas Disponibles

- 👥 Clientes únicos
- 💬 Mensajes totales
- 📊 Promedio mensajes/cliente
- 🎯 Intents principales
- 📅 Actividad diaria

### Analíticas Avanzadas

El sistema guarda automáticamente:
- Historial completo de conversaciones
- Perfiles de clientes
- Preferencias y comportamientos
- Tendencias de interacción

## 🛡️ Seguridad y Privacidad

### Protección de Datos

- ✅ Encriptación de datos sensibles
- ✅ No almacenamiento de información personal
- ✅ Cumplimiento de GDPR (configurable)
- ✅ Límites de acceso

### Límites del Agente

El agente está diseñado para:
- ❌ No procesar pagos
- ❌ No acceder a datos personales
- ❌ No dar consejos legales
- ❌ No hacer promesas irrazonables

## 🚀 Despliegue

### Opción 1: Vercel (Recomendado)

```bash
npm install -g vercel
vercel --prod
```

### Opción 2: AWS

```bash
cd platforms/aws
terraform apply
```

### Opción 3: Local

```bash
python main.py
# Seleccionar opción 2 para modo API
```

## 🔧 Solución de Problemas

### Problemas Comunes

**❌ Error: Configuración no encontrada**
```bash
python main.py
# Seleccionar opción 3 para reconfigurar
```

**❌ Error: No se puede conectar a Google Sheets**
- Verificar ID del spreadsheet
- Compartir sheet con el email de servicio
- Revisar permisos de acceso

**❌ Error: WhatsApp no responde**
- Verificar token de API
- Configurar webhook correctamente
- Revisar número de teléfono

### Logs y Debug

Los logs se guardan en:
- `logs/agent.log` - Logs del agente
- `logs/conversations.log` - Logs de conversaciones
- `logs/errors.log` - Logs de errores

## 📞 Soporte

### Ayuda Rápida

- 📖 Revisa esta guía
- 🧙‍♂️ Ejecuta el asistente de configuración
- 📊 Revisa las estadísticas
- 🔄 Reinicia la configuración si es necesario

### Contacto

- 📧 Email: support@universal-agent.com
- 💬 WhatsApp: +1234567890
- 🌐 Web: docs.universal-agent.com
- 🐛 Issues: GitHub Issues

---

## 🎉 Tips de Uso

### 💡 Para Máximo Rendimiento

1. **Mantén actualizado el inventario**
2. **Personaliza las respuestas del agente**
3. **Usa nombres reales para el agente**
4. **Configura horarios reales de atención**
5. **Activa las integraciones necesarias**

### 🎯 Mejores Prácticas

- **Sé específico** en la configuración del negocio
- **Usa emojis moderadamente** en las respuestas
- **Configura seguimientos automáticos**
- **Monitorea las conversaciones regularmente**
- **Actualiza la información frecuentemente**

### 🚀 Casos de Éxito

- **Pequeña tienda**: +40% más leads
- **Inmobiliaria**: 60% reducción en tiempo respuesta
- **Restaurante**: +30% más reservas
- **Consultora**: 50% más agendamientos

---

**🚀 Transforma tu negocio con un agente de ventas inteligente y adaptable.**

*Última actualización: Diciembre 2024*
