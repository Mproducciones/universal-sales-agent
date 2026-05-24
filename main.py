"""
🤖 Universal Sales Agent - Main Entry Point
Punto de entrada principal para el agente de ventas universal
"""

import os
import sys
import json
from typing import Dict, Any

# Agregar rutas al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.agent import UniversalSalesAgent
from core.conversation_manager import ConversationManager
from ui.setup_wizard import SetupWizard

class UniversalSalesAgentApp:
    """
    Aplicación principal del agente universal
    """
    
    def __init__(self):
        self.config_path = "config/"
        self.data_path = "data/"
        self.agent = None
        self.conversation_manager = None
        
        # Verificar si existe configuración
        if not self.config_exists():
            print("🧙‍♂️ Bienvenido a Universal Sales Agent!")
            print("Parece que es tu primera vez aquí. Vamos a configurar tu agente.")
            self.run_initial_setup()
        else:
            print("🚀 Iniciando Universal Sales Agent...")
            self.initialize_agent()
    
    def config_exists(self) -> bool:
        """Verificar si existe configuración"""
        return os.path.exists(os.path.join(self.config_path, "business_config.json"))
    
    def run_initial_setup(self):
        """Ejecutar configuración inicial"""
        wizard = SetupWizard()
        wizard.run_setup()
        
        # Después de la configuración, inicializar el agente
        if self.config_exists():
            self.initialize_agent()
        else:
            print("❌ No se pudo completar la configuración. Por favor intenta nuevamente.")
            sys.exit(1)
    
    def initialize_agent(self):
        """Inicializar el agente y gestor de conversaciones"""
        try:
            # Crear directorios necesarios
            os.makedirs(self.data_path, exist_ok=True)
            
            # Inicializar agente
            self.agent = UniversalSalesAgent(self.config_path)
            
            # Inicializar gestor de conversaciones
            self.conversation_manager = ConversationManager(self.data_path)
            
            print(f"✅ Agente '{self.agent.get_agent_info()['name']}' inicializado exitosamente")
            print(f"🏢 Negocio: {self.agent.get_business_info()['name']}")
            print(f"🏭 Industria: {self.agent.get_business_info()['industry']}")
            
        except Exception as e:
            print(f"❌ Error inicializando el agente: {str(e)}")
            sys.exit(1)
    
    def run_interactive_mode(self):
        """Ejecutar modo interactivo de prueba"""
        print("\n💬 Modo Interactivo de Prueba")
        print("=" * 40)
        print("Escribe 'salir' para terminar, 'stats' para ver estadísticas")
        print("-" * 40)
        
        customer_id = "test_user"
        
        while True:
            try:
                # Obtener entrada del usuario
                user_input = input("\n👤 Tú: ").strip()
                
                if user_input.lower() == 'salir':
                    print("👋 ¡Hasta luego!")
                    break
                
                if user_input.lower() == 'stats':
                    self.show_stats()
                    continue
                
                if user_input.lower() == 'help':
                    self.show_help()
                    continue
                
                if not user_input:
                    continue
                
                # Procesar mensaje con el agente
                response = self.agent.process_message(user_input, customer_id)
                
                # Mostrar respuesta del agente
                print(f"\n🤖 {response['agent_name']}: {response['text']}")
                
                # Mostrar sugerencias si hay
                if response.get('suggestions'):
                    print("\n💡 Sugerencias:")
                    for suggestion in response['suggestions']:
                        print(f"   • {suggestion}")
                
                # Mostrar si requiere seguimiento
                if response.get('requires_follow_up'):
                    print("\n📝 Nota: Esta conversación requiere seguimiento.")
                
                # Mostrar si necesita escalado
                if response.get('escalation_needed'):
                    print("\n⚠️ Nota: Esta consulta requiere atención humana.")
                
            except KeyboardInterrupt:
                print("\n👋 ¡Hasta luego!")
                break
            except Exception as e:
                print(f"❌ Error: {str(e)}")
    
    def show_stats(self):
        """Mostrar estadísticas del agente"""
        print("\n📊 Estadísticas del Agente")
        print("-" * 30)
        
        # Estadísticas del agente
        agent_stats = self.agent.get_business_stats()
        print(f"🤖 Agente: {agent_stats['agent_name']}")
        print(f"🏢 Negocio: {agent_stats['business_name']}")
        print(f"👥 Clientes únicos: {agent_stats['total_customers']}")
        print(f"💬 Mensajes totales: {agent_stats['total_messages']}")
        print(f"📈 Promedio mensajes/cliente: {agent_stats['average_messages_per_customer']:.1f}")
        
        # Estadísticas de conversaciones
        conversation_stats = self.conversation_manager.get_analytics(days=7)
        print(f"\n📈 Últimos 7 días:")
        print(f"   Mensajes: {conversation_stats['total_messages']}")
        print(f"   Clientes: {conversation_stats['unique_customers']}")
        
        if conversation_stats['top_intents']:
            print(f"   Intents principales: {', '.join([intent for intent, _ in conversation_stats['top_intents'][:3]])}")
    
    def show_help(self):
        """Mostrar ayuda del modo interactivo"""
        print("\n❓ Comandos disponibles:")
        print("   help     - Muestra esta ayuda")
        print("   stats    - Muestra estadísticas")
        print("   salir    - Termina la conversación")
        print("\n💡 Ejemplos de mensajes:")
        print("   'Hola, ¿qué tienen disponible?'")
        print("   '¿Cuánto cuesta el producto X?'")
        print("   '¿Puedo agendar una visita?'")
        print("   '¿Cuáles son sus horarios?'")
    
    def run_api_mode(self):
        """Ejecutar modo API (para producción)"""
        from integrations.whatsapp.webhook_handler import WebhookHandler
        
        print("\n🌐 Modo API - Webhook Handler")
        print("=" * 40)
        print("Iniciando servidor webhook para WhatsApp...")
        
        try:
            handler = WebhookHandler(self.agent, self.conversation_manager)
            handler.start_server()
        except Exception as e:
            print(f"❌ Error iniciando servidor: {str(e)}")
    
    def show_menu(self):
        """Mostrar menú principal"""
        print("\n🎯 Universal Sales Agent - Menú Principal")
        print("=" * 45)
        print("1. 💬 Modo Interactivo (Prueba)")
        print("2. 🌐 Modo API (Producción)")
        print("3. ⚙️ Reconfigurar Agente")
        print("4. 📊 Ver Estadísticas")
        print("5. 📚 Ver Documentación")
        print("6. 🚪 Salir")
        print("-" * 45)
    
    def reconfigure_agent(self):
        """Reconfigurar el agente"""
        print("\n⚙️ Reconfiguración del Agente")
        print("=" * 30)
        
        confirm = input("¿Estás seguro de que quieres reconfigurar el agente? (s/n): ").strip().lower()
        
        if confirm == 's':
            # Hacer backup de configuración actual
            self.backup_current_config()
            
            # Ejecutar wizard de configuración
            wizard = SetupWizard()
            wizard.run_setup()
            
            # Reinicializar agente
            self.initialize_agent()
            
            print("✅ Agente reconfigurado exitosamente.")
        else:
            print("❌ Reconfiguración cancelada.")
    
    def backup_current_config(self):
        """Hacer backup de configuración actual"""
        import shutil
        from datetime import datetime
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = f"config_backup_{timestamp}"
        
        if os.path.exists(self.config_path):
            shutil.copytree(self.config_path, backup_path)
            print(f"📦 Backup guardado en: {backup_path}")
    
    def show_documentation(self):
        """Mostrar documentación"""
        print("\n📚 Documentación de Universal Sales Agent")
        print("=" * 45)
        
        docs = [
            ("📖 Guía de Usuario", "docs/user_guide.md"),
            ("🔧 Guía de Configuración", "docs/setup_guide.md"),
            ("📡 Referencia de API", "docs/api_reference.md"),
            ("🚀 Guía de Despliegue", "docs/deployment_guide.md"),
            ("🎭 Templates por Industria", "templates/"),
            ("🔗 Integraciones", "integrations/")
        ]
        
        for name, path in docs:
            exists = "✅" if os.path.exists(path) else "❌"
            print(f"   {exists} {name} - {path}")
        
        print(f"\n🌐 Documentación online: https://docs.universal-agent.com")
    
    def run(self):
        """Ejecutar aplicación principal"""
        try:
            while True:
                self.show_menu()
                
                choice = input("\nSelecciona una opción (1-6): ").strip()
                
                if choice == '1':
                    self.run_interactive_mode()
                elif choice == '2':
                    self.run_api_mode()
                elif choice == '3':
                    self.reconfigure_agent()
                elif choice == '4':
                    self.show_stats()
                elif choice == '5':
                    self.show_documentation()
                elif choice == '6':
                    print("\n👋 ¡Gracias por usar Universal Sales Agent!")
                    break
                else:
                    print("❌ Opción no válida. Intenta nuevamente.")
        
        except KeyboardInterrupt:
            print("\n👋 ¡Hasta luego!")
        except Exception as e:
            print(f"❌ Error inesperado: {str(e)}")

def main():
    """Función principal"""
    print("🤖 Universal Sales Agent v1.0")
    print("=" * 40)
    print("Agente de ventas universal para cualquier tipo de negocio")
    print("🚀 Compatible con múltiples industrias y plataformas")
    print("-" * 40)
    
    try:
        app = UniversalSalesAgentApp()
        app.run()
    except Exception as e:
        print(f"❌ Error fatal: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
