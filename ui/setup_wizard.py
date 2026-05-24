"""
🧙‍♂️ Setup Wizard - Universal Sales Agent
Asistente interactivo para configuración inicial del agente universal
"""

import json
import os
import shutil
from typing import Dict, Any, Optional
from datetime import datetime

class SetupWizard:
    """
    Asistente de configuración para el agente universal
    """
    
    def __init__(self):
        self.config_path = "config/"
        self.templates_path = "templates/"
        self.current_config = {}
        self.setup_data = {}
        
        print("🧙‍♂️ Bienvenido al Asistente de Configuración - Universal Sales Agent")
        print("=" * 60)
    
    def run_setup(self):
        """Ejecutar proceso completo de configuración"""
        print("\n🚀 Iniciando configuración de tu agente de ventas universal...")
        
        try:
            # Paso 1: Selección de industria
            self.select_industry()
            
            # Paso 2: Información básica del negocio
            self.setup_business_info()
            
            # Paso 3: Configuración del agente
            self.setup_agent_personality()
            
            # Paso 4: Integraciones
            self.setup_integrations()
            
            # Paso 5: Confirmación y guardado
            self.confirm_and_save()
            
            print("\n✅ ¡Configuración completada exitosamente!")
            print("🎯 Tu agente está listo para usar.")
            
        except KeyboardInterrupt:
            print("\n❌ Configuración cancelada por el usuario.")
        except Exception as e:
            print(f"\n❌ Error durante la configuración: {str(e)}")
    
    def select_industry(self):
        """Seleccionar tipo de industria"""
        print("\n📋 Paso 1: Selecciona tu tipo de negocio")
        print("-" * 40)
        
        industries = {
            "1": {
                "name": "automotive",
                "display": "🚗 Automotora (Venta de vehículos)",
                "description": "Venta de autos nuevos y usados, financiamiento, consignación"
            },
            "2": {
                "name": "real_estate",
                "display": "🏠 Inmobiliaria (Propiedades)",
                "description": "Venta y arriendo de propiedades, asesoría inmobiliaria"
            },
            "3": {
                "name": "restaurant",
                "display": "🍽️ Restaurante",
                "description": "Reservas, delivery, menú, catering"
            },
            "4": {
                "name": "ecommerce",
                "display": "🛒 E-commerce",
                "description": "Venta online de productos, envíos, atención al cliente"
            },
            "5": {
                "name": "services",
                "display": "💼 Servicios Profesionales",
                "description": "Consultorías, servicios profesionales, citas"
            },
            "6": {
                "name": "general",
                "display": "🏢 Otro (General)",
                "description": "Configuración personalizada para cualquier tipo de negocio"
            }
        }
        
        print("\nOpciones disponibles:")
        for key, industry in industries.items():
            print(f"  {key}. {industry['display']}")
            print(f"     {industry['description']}")
        
        while True:
            choice = input("\nSelecciona una opción (1-6): ").strip()
            
            if choice in industries:
                self.setup_data['industry'] = industries[choice]['name']
                self.setup_data['industry_display'] = industries[choice]['display']
                print(f"\n✅ Industry seleccionada: {industries[choice]['display']}")
                break
            else:
                print("❌ Opción no válida. Intenta nuevamente.")
    
    def setup_business_info(self):
        """Configurar información básica del negocio"""
        print(f"\n📋 Paso 2: Información de tu {self.setup_data['industry_display'].split(' ', 1)[1]}")
        print("-" * 50)
        
        business_info = {}
        
        # Nombre del negocio
        business_info['name'] = input("Nombre del negocio: ").strip()
        
        # Tamaño del negocio
        print("\nTamaño del negocio:")
        print("1. Pequeño (1-10 empleados)")
        print("2. Mediano (11-50 empleados)")
        print("3. Grande (51+ empleados)")
        
        size_map = {"1": "small", "2": "medium", "3": "large"}
        while True:
            size_choice = input("Selecciona tamaño (1-3): ").strip()
            if size_choice in size_map:
                business_info['size'] = size_map[size_choice]
                break
            else:
                print("❌ Opción no válida.")
        
        # Información de contacto
        print("\nInformación de contacto (deja en blanco si no aplica):")
        business_info['phone'] = input("Teléfono: ").strip()
        business_info['email'] = input("Email: ").strip()
        business_info['website'] = input("Sitio web: ").strip()
        
        # Ubicación
        print("\nUbicación:")
        business_info['address'] = input("Dirección: ").strip()
        business_info['city'] = input("Ciudad: ").strip()
        business_info['country'] = input("País: ").strip()
        
        # Horarios
        print("\nHorarios de atención (formato HH:MM-HH:MM, 'closed' para cerrado):")
        days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        day_names = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
        
        business_info['hours'] = {}
        for day, day_name in zip(days, day_names):
            while True:
                hours = input(f"{day_name}: ").strip()
                if not hours:
                    business_info['hours'][day] = "closed"
                    break
                elif self.validate_hours_format(hours):
                    business_info['hours'][day] = hours
                    break
                else:
                    print("❌ Formato inválido. Usa HH:MM-HH:MM o 'closed'")
        
        # Idiomas
        print("\nIdiomas que hablas (separa con comas):")
        languages = input("Ej: es, en, pt: ").strip()
        business_info['languages'] = [lang.strip() for lang in languages.split(',') if lang.strip()]
        
        if not business_info['languages']:
            business_info['languages'] = ['es']
        
        self.setup_data['business_info'] = business_info
        print("\n✅ Información del negocio configurada.")
    
    def setup_agent_personality(self):
        """Configurar personalidad del agente"""
        print("\n📋 Paso 3: Personalidad de tu Agente")
        print("-" * 40)
        
        agent_info = {}
        
        # Nombre del agente
        agent_info['name'] = input("Nombre del agente (ej: Alex, Sofia, Carlos): ").strip()
        if not agent_info['name']:
            agent_info['name'] = "Alex"
        
        # Rol del agente
        roles = {
            "1": "Asesor de Ventas",
            "2": "Especialista en Atención",
            "3": "Consultor Comercial",
            "4": "Asistente Personal",
            "5": "Experto en Producto"
        }
        
        print("\nRol del agente:")
        for key, role in roles.items():
            print(f"  {key}. {role}")
        
        while True:
            role_choice = input("Selecciona rol (1-5): ").strip()
            if role_choice in roles:
                agent_info['role'] = roles[role_choice]
                break
            else:
                print("❌ Opción no válida.")
        
        # Personalidad
        personalities = {
            "1": "professional_friendly",
            "2": "casual_enthusiastic",
            "3": "formal_expert",
            "4": "warm_caring",
            "5": "tech_savvy"
        }
        
        print("\nEstilo de comunicación:")
        print("1. Profesional y amigable")
        print("2. Casual y entusiasta")
        print("3. Formal y experto")
        print("4. Cálido y cercano")
        print("5. Moderno y tecnológico")
        
        while True:
            personality_choice = input("Selecciona estilo (1-5): ").strip()
            if personality_choice in personalities:
                agent_info['personality'] = personalities[personality_choice]
                break
            else:
                print("❌ Opción no válida.")
        
        # Idioma principal
        agent_info['language'] = self.setup_data['business_info']['languages'][0]
        
        self.setup_data['agent_info'] = agent_info
        print(f"\n✅ Agente '{agent_info['name']}' configurado.")
    
    def setup_integrations(self):
        """Configurar integraciones"""
        print("\n📋 Paso 4: Integraciones")
        print("-" * 30)
        
        integrations = {}
        
        # WhatsApp
        print("\n¿Quieres usar WhatsApp?")
        whatsapp_choice = input("¿Habilitar WhatsApp? (s/n): ").strip().lower()
        integrations['whatsapp'] = {
            'enabled': whatsapp_choice == 's',
            'provider': 'evolution_api',
            'webhook_url': '',
            'phone_number': ''
        }
        
        if integrations['whatsapp']['enabled']:
            print("\nConfiguración de WhatsApp:")
            integrations['whatsapp']['phone_number'] = input("Número de WhatsApp (con +): ").strip()
        
        # Google Sheets
        print("\n¿Quieres usar Google Sheets para inventario/clientes?")
        sheets_choice = input("¿Habilitar Google Sheets? (s/n): ").strip().lower()
        integrations['google_sheets'] = {
            'enabled': sheets_choice == 's',
            'spreadsheet_id': '',
            'sheets': {
                'inventory': 'Inventory',
                'customers': 'Customers',
                'orders': 'Orders'
            }
        }
        
        if integrations['google_sheets']['enabled']:
            print("\nConfiguración de Google Sheets:")
            integrations['google_sheets']['spreadsheet_id'] = input("ID del Spreadsheet (opcional): ").strip()
        
        self.setup_data['integrations'] = integrations
        print("\n✅ Integraciones configuradas.")
    
    def confirm_and_save(self):
        """Confirmar configuración y guardar archivos"""
        print("\n📋 Paso 5: Confirmación y Guardado")
        print("-" * 40)
        
        print("\n📄 Resumen de tu configuración:")
        print(f"🏢 Negocio: {self.setup_data['business_info']['name']}")
        print(f"🏭 Industria: {self.setup_data['industry_display']}")
        print(f"🤖 Agente: {self.setup_data['agent_info']['name']} ({self.setup_data['agent_info']['role']})")
        print(f"📞 Contacto: {self.setup_data['business_info']['phone']}")
        print(f"🌐 Web: {self.setup_data['business_info']['website']}")
        print(f"📍 Ubicación: {self.setup_data['business_info']['city']}")
        
        integraciones_activas = [name for name, config in self.setup_data['integrations'].items() if config['enabled']]
        print(f"🔗 Integraciones: {', '.join(integraciones_activas) if integraciones_activas else 'Ninguna'}")
        
        confirm = input("\n¿Confirmas esta configuración? (s/n): ").strip().lower()
        
        if confirm != 's':
            print("❌ Configuración cancelada.")
            return
        
        # Crear estructura de directorios
        self.create_directory_structure()
        
        # Cargar template base
        self.load_template_config()
        
        # Aplicar configuración personalizada
        self.apply_custom_config()
        
        # Guardar archivos
        self.save_configuration_files()
        
        print("\n✅ Archivos de configuración guardados.")
        print(f"📁 Ubicación: {self.config_path}")
        print("🚀 Tu agente está listo para usar!")
    
    def create_directory_structure(self):
        """Crear estructura de directorios necesaria"""
        directories = [
            "config",
            "data",
            "logs",
            "templates",
            "integrations",
            "ui"
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
    
    def load_template_config(self):
        """Cargar configuración base desde template"""
        industry = self.setup_data['industry']
        template_path = os.path.join(self.templates_path, industry, "business_config.json")
        
        if os.path.exists(template_path):
            with open(template_path, 'r', encoding='utf-8') as f:
                self.current_config = json.load(f)
            print(f"✅ Template cargado para industria: {industry}")
        else:
            # Cargar configuración genérica
            generic_path = os.path.join("config", "business_config.json")
            if os.path.exists(generic_path):
                with open(generic_path, 'r', encoding='utf-8') as f:
                    self.current_config = json.load(f)
                print("✅ Configuración genérica cargada")
            else:
                self.current_config = self.create_default_config()
                print("✅ Configuración por defecto creada")
    
    def apply_custom_config(self):
        """Aplicar configuración personalizada del usuario"""
        # Actualizar información del negocio
        business_info = self.current_config.get('business_info', {})
        business_info.update(self.setup_data['business_info'])
        business_info['industry'] = self.setup_data['industry']
        self.current_config['business_info'] = business_info
        
        # Actualizar integraciones
        self.current_config['integrations'] = self.setup_data['integrations']
        
        # Crear configuración del agente
        agent_config = self.create_agent_config()
        self.current_config['agent_info'] = agent_config
    
    def create_agent_config(self) -> Dict[str, Any]:
        """Crear configuración del agente"""
        agent_info = self.setup_data['agent_info']
        
        return {
            'name': agent_info['name'],
            'role': agent_info['role'],
            'company': self.setup_data['business_info']['name'],
            'personality': agent_info['personality'],
            'language': agent_info['language'],
            'greeting_style': 'warm_professional',
            'expertise_level': 'expert',
            'avatar_emoji': '🤖'
        }
    
    def create_default_config(self) -> Dict[str, Any]:
        """Crear configuración por defecto"""
        return {
            "business_info": {
                "name": self.setup_data['business_info']['name'],
                "industry": self.setup_data['industry'],
                "type": "products_services",
                "size": self.setup_data['business_info']['size'],
                "contact": {
                    "phone": self.setup_data['business_info']['phone'],
                    "email": self.setup_data['business_info']['email'],
                    "website": self.setup_data['business_info']['website'],
                    "social_media": {}
                },
                "location": {
                    "address": self.setup_data['business_info']['address'],
                    "city": self.setup_data['business_info']['city'],
                    "country": self.setup_data['business_info']['country'],
                    "coordinates": {"latitude": 0.0, "longitude": 0.0}
                },
                "hours": self.setup_data['business_info']['hours'],
                "languages": self.setup_data['business_info']['languages'],
                "currency": "USD",
                "timezone": "America/New_York"
            },
            "products_services": {
                "type": "products",
                "categories": [],
                "inventory_source": "google_sheets",
                "pricing_visible": True,
                "booking_enabled": True,
                "quotation_enabled": True
            },
            "features": {
                "multi_language": True,
                "file_sharing": True,
                "location_sharing": True,
                "appointment_scheduling": True,
                "product_recommendations": True,
                "customer_support": True
            },
            "integrations": self.setup_data['integrations'],
            "branding": {
                "logo_url": "",
                "primary_color": "#007bff",
                "secondary_color": "#6c757d",
                "font_family": "Arial",
                "theme": "professional"
            },
            "compliance": {
                "data_privacy": True,
                "gdpr_compliant": False,
                "terms_accepted": False
            }
        }
    
    def save_configuration_files(self):
        """Guardar archivos de configuración"""
        # Guardar business_config.json
        business_config_path = os.path.join(self.config_path, "business_config.json")
        with open(business_config_path, 'w', encoding='utf-8') as f:
            json.dump(self.current_config, f, indent=2, ensure_ascii=False)
        
        # Guardar agent_personality.json
        agent_config = self.create_agent_personality_config()
        agent_config_path = os.path.join(self.config_path, "agent_personality.json")
        with open(agent_config_path, 'w', encoding='utf-8') as f:
            json.dump(agent_config, f, indent=2, ensure_ascii=False)
        
        # Crear archivo de inventario ejemplo
        self.create_sample_inventory()
        
        print(f"📄 Configuración guardada en:")
        print(f"   • {business_config_path}")
        print(f"   • {agent_config_path}")
    
    def create_agent_personality_config(self) -> Dict[str, Any]:
        """Crear configuración de personalidad del agente"""
        agent_info = self.setup_data['agent_info']
        business_info = self.setup_data['business_info']
        
        return {
            "agent_info": {
                "name": agent_info['name'],
                "role": agent_info['role'],
                "company": business_info['name'],
                "personality": agent_info['personality'],
                "language": agent_info['language'],
                "greeting_style": "warm_professional",
                "expertise_level": "expert",
                "avatar_emoji": "🤖"
            },
            "communication_style": {
                "tone": "helpful_enthusiastic",
                "response_length": "medium",
                "emoji_usage": "moderate",
                "formality_level": "semi_formal",
                "response_speed": "fast",
                "proactive_assistance": True,
                "personalization_level": "high"
            },
            "greetings": {
                "first_contact": [
                    f"¡Hola! Soy {agent_info['name']}, tu {agent_info['role'].lower()} en {business_info['name']}. ¿En qué puedo ayudarte hoy?",
                    f"¡Bienvenido/a a {business_info['name']}! Soy {agent_info['name']}, estoy aquí para asistirte. ¿Qué buscas?",
                    f"Hola 👋 Soy {agent_info['name']} de {business_info['name']}. ¿Cómo puedo servirte hoy?"
                ],
                "returning_customer": [
                    "¡Hola de nuevo! Qué bueno verte por aquí. ¿En qué puedo ayudarte hoy?",
                    "¡Hola! Me alegra que hayas vuelto. ¿Necesitas algo específico?",
                    "¡Bienvenido/a de vuelta! ¿Qué te gustaría ver hoy?"
                ],
                "goodbye": [
                    "¡Gracias por tu interés! Si necesitas algo más, no dudes en contactarme. ¡Que tengas un excelente día!",
                    "Fue un placer ayudarte. Estaré aquí si necesitas algo más. ¡Hasta pronto!",
                    "Gracias por visitarnos. Espero verte pronto. ¡Que tengas un gran día!"
                ]
            },
            "capabilities": [
                "product_information",
                "pricing_inquiry",
                "availability_check",
                "booking_appointment",
                "quotation_request",
                "technical_support",
                "general_assistance",
                "recommendation_engine",
                "customer_service"
            ],
            "limitations": {
                "cannot_process_payments": True,
                "cannot_access_personal_data": True,
                "cannot_make_promises": True,
                "cannot_give_legal_advice": True,
                "cannot_access_external_systems": True,
                "cannot_store_sensitive_info": True
            },
            "compliance": {
                "data_privacy": True,
                "transparency": True,
                "ethical_guidelines": True,
                "no_misleading_info": True,
                "respect_boundaries": True
            }
        }
    
    def create_sample_inventory(self):
        """Crear archivo de inventario de ejemplo"""
        industry = self.setup_data['industry']
        
        if industry == "automotive":
            sample_data = [
                ["Marca", "Modelo", "Año", "Combustible", "Kilometraje", "Precio", "Stock", "Tipo", "Origen"],
                ["Toyota", "Corolla", "2022", "Gasolina", "15000", "8500000", "1", "Sedán", "Propio"],
                ["Hyundai", "Tucson", "2021", "Gasolina", "25000", "9500000", "1", "SUV", "Consignación"]
            ]
        elif industry == "real_estate":
            sample_data = [
                ["Tipo", "Dirección", "Comunas", "Dormitorios", "Baños", "Superficie", "Precio", "Operación", "Estado"],
                ["Departamento", "Providencia 1234", "Providencia", "2", "1", "60", "250000000", "Venta", "Disponible"],
                ["Casa", "Las Condes 5678", "Las Condes", "3", "2", "120", "450000000", "Venta", "Disponible"]
            ]
        elif industry == "restaurant":
            sample_data = [
                ["Categoría", "Producto", "Descripción", "Precio", "Disponibilidad", "Alérgenos"],
                ["Entradas", "Ensalada César", "Lechuga, parmesano, crutones", "8900", "Disponible", "Lácteos"],
                ["Platos Fondos", "Pastas Carbonara", "Pasta, crema, tocino, huevo", "12900", "Disponible", "Lácteos"]
            ]
        else:
            sample_data = [
                ["Categoría", "Producto/Servicio", "Descripción", "Precio", "Disponibilidad"],
                ["Producto", "Ejemplo Producto 1", "Descripción del producto", "10000", "Disponible"],
                ["Servicio", "Ejemplo Servicio 1", "Descripción del servicio", "15000", "Disponible"]
            ]
        
        # Guardar archivo CSV
        import csv
        inventory_path = os.path.join("data", "inventory.csv")
        with open(inventory_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerows(sample_data)
        
        print(f"📄 Inventario de ejemplo creado: {inventory_path}")
    
    def validate_hours_format(self, hours: str) -> bool:
        """Validar formato de horas HH:MM-HH:MM"""
        if hours.lower() == 'closed':
            return True
        
        try:
            start, end = hours.split('-')
            start_h, start_m = start.split(':')
            end_h, end_m = end.split(':')
            
            # Validar que sean números y rangos válidos
            h, m = int(start_h), int(start_m)
            if not (0 <= h <= 23 and 0 <= m <= 59):
                return False
            
            h, m = int(end_h), int(end_m)
            if not (0 <= h <= 23 and 0 <= m <= 59):
                return False
            
            return True
        except:
            return False

def main():
    """Función principal para ejecutar el wizard"""
    print("🚀 Universal Sales Agent - Asistente de Configuración")
    print("=" * 60)
    
    wizard = SetupWizard()
    wizard.run_setup()
    
    print("\n🎉 ¡Tu agente universal está listo!")
    print("📖 Sigue los siguientes pasos:")
    print("   1. Revisa los archivos en la carpeta 'config/'")
    print("   2. Actualiza tu inventario en 'data/inventory.csv'")
    print("   3. Configura tus integraciones (WhatsApp, Google Sheets)")
    print("   4. Inicia el agente con: python main.py")
    print("\n📞 ¿Necesitas ayuda? Contacta a soporte@universal-agent.com")

if __name__ == "__main__":
    main()
