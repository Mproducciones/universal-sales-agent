"""
💬 Conversation Manager - Universal Sales Agent
Gestor de conversaciones inteligente con contexto y memoria
"""

import json
import os
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import uuid
from dataclasses import dataclass, asdict

@dataclass
class ConversationMessage:
    """Mensaje de conversación"""
    id: str
    customer_id: str
    message: str
    sender: str  # 'user' or 'agent'
    intent: Optional[str]
    timestamp: datetime
    metadata: Dict[str, Any]

@dataclass
class CustomerProfile:
    """Perfil de cliente"""
    id: str
    name: Optional[str]
    phone: Optional[str]
    email: Optional[str]
    preferences: Dict[str, Any]
    interaction_count: int
    last_interaction: datetime
    created_at: datetime
    tags: List[str]

class ConversationManager:
    """
    Gestor de conversaciones con memoria y contexto
    """
    
    def __init__(self, storage_path: str = "data/"):
        self.storage_path = storage_path
        self.conversations: Dict[str, List[ConversationMessage]] = {}
        self.customer_profiles: Dict[str, CustomerProfile] = {}
        
        # Crear directorio de datos si no existe
        os.makedirs(storage_path, exist_ok=True)
        
        # Cargar datos existentes
        self.load_conversations()
        self.load_customer_profiles()
    
    def load_conversations(self):
        """Cargar conversaciones desde archivo"""
        try:
            file_path = os.path.join(self.storage_path, 'conversations.json')
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                for customer_id, messages in data.items():
                    self.conversations[customer_id] = []
                    for msg_data in messages:
                        msg = ConversationMessage(
                            id=msg_data['id'],
                            customer_id=msg_data['customer_id'],
                            message=msg_data['message'],
                            sender=msg_data['sender'],
                            intent=msg_data.get('intent'),
                            timestamp=datetime.fromisoformat(msg_data['timestamp']),
                            metadata=msg_data.get('metadata', {})
                        )
                        self.conversations[customer_id].append(msg)
                
                print(f"✅ {len(self.conversations)} conversaciones cargadas")
        except Exception as e:
            print(f"❌ Error cargando conversaciones: {str(e)}")
    
    def load_customer_profiles(self):
        """Cargar perfiles de cliente desde archivo"""
        try:
            file_path = os.path.join(self.storage_path, 'customer_profiles.json')
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                for customer_id, profile_data in data.items():
                    profile = CustomerProfile(
                        id=profile_data['id'],
                        name=profile_data.get('name'),
                        phone=profile_data.get('phone'),
                        email=profile_data.get('email'),
                        preferences=profile_data.get('preferences', {}),
                        interaction_count=profile_data.get('interaction_count', 0),
                        last_interaction=datetime.fromisoformat(profile_data['last_interaction']),
                        created_at=datetime.fromisoformat(profile_data['created_at']),
                        tags=profile_data.get('tags', [])
                    )
                    self.customer_profiles[customer_id] = profile
                
                print(f"✅ {len(self.customer_profiles)} perfiles de cliente cargados")
        except Exception as e:
            print(f"❌ Error cargando perfiles: {str(e)}")
    
    def save_conversations(self):
        """Guardar conversaciones a archivo"""
        try:
            file_path = os.path.join(self.storage_path, 'conversations.json')
            data = {}
            
            for customer_id, messages in self.conversations.items():
                data[customer_id] = []
                for msg in messages:
                    msg_data = asdict(msg)
                    msg_data['timestamp'] = msg.timestamp.isoformat()
                    data[customer_id].append(msg_data)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
        except Exception as e:
            print(f"❌ Error guardando conversaciones: {str(e)}")
    
    def save_customer_profiles(self):
        """Guardar perfiles de cliente a archivo"""
        try:
            file_path = os.path.join(self.storage_path, 'customer_profiles.json')
            data = {}
            
            for customer_id, profile in self.customer_profiles.items():
                profile_data = asdict(profile)
                profile_data['last_interaction'] = profile.last_interaction.isoformat()
                profile_data['created_at'] = profile.created_at.isoformat()
                data[customer_id] = profile_data
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
        except Exception as e:
            print(f"❌ Error guardando perfiles: {str(e)}")
    
    def add_message(self, customer_id: str, message: str, sender: str, intent: Optional[str] = None, metadata: Dict[str, Any] = None) -> str:
        """
        Agregar mensaje a la conversación
        
        Args:
            customer_id: ID del cliente
            message: Contenido del mensaje
            sender: 'user' o 'agent'
            intent: Intent del mensaje
            metadata: Metadatos adicionales
            
        Returns:
            ID del mensaje creado
        """
        msg_id = str(uuid.uuid4())
        
        conversation_msg = ConversationMessage(
            id=msg_id,
            customer_id=customer_id,
            message=message,
            sender=sender,
            intent=intent,
            timestamp=datetime.now(),
            metadata=metadata or {}
        )
        
        # Agregar a conversación
        if customer_id not in self.conversations:
            self.conversations[customer_id] = []
        
        self.conversations[customer_id].append(conversation_msg)
        
        # Actualizar perfil de cliente
        self.update_customer_profile(customer_id, message, sender)
        
        # Guardar cambios
        self.save_conversations()
        self.save_customer_profiles()
        
        return msg_id
    
    def get_conversation(self, customer_id: str, limit: int = 50) -> List[ConversationMessage]:
        """
        Obtener conversación de un cliente
        
        Args:
            customer_id: ID del cliente
            limit: Límite de mensajes a retornar
            
        Returns:
            Lista de mensajes
        """
        if customer_id not in self.conversations:
            return []
        
        return self.conversations[customer_id][-limit:]
    
    def get_recent_conversations(self, hours: int = 24, limit: int = 100) -> List[ConversationMessage]:
        """
        Obtener conversaciones recientes
        
        Args:
            hours: Horas hacia atrás
            limit: Límite de mensajes
            
        Returns:
            Lista de mensajes recientes
        """
        cutoff_time = datetime.now() - timedelta(hours=hours)
        recent_messages = []
        
        for messages in self.conversations.values():
            for msg in messages:
                if msg.timestamp >= cutoff_time:
                    recent_messages.append(msg)
        
        # Ordenar por timestamp (más reciente primero)
        recent_messages.sort(key=lambda x: x.timestamp, reverse=True)
        
        return recent_messages[:limit]
    
    def update_customer_profile(self, customer_id: str, message: str, sender: str):
        """Actualizar perfil de cliente"""
        # Crear perfil si no existe
        if customer_id not in self.customer_profiles:
            self.customer_profiles[customer_id] = CustomerProfile(
                id=customer_id,
                name=None,
                phone=None,
                email=None,
                preferences={},
                interaction_count=0,
                last_interaction=datetime.now(),
                created_at=datetime.now(),
                tags=[]
            )
        
        profile = self.customer_profiles[customer_id]
        
        # Actualizar contador y última interacción
        profile.interaction_count += 1
        profile.last_interaction = datetime.now()
        
        # Extraer información del mensaje (simple)
        if sender == 'user':
            self.extract_customer_info(profile, message)
        
        # Agregar tags basados en contenido
        self.add_contextual_tags(profile, message)
    
    def extract_customer_info(self, profile: CustomerProfile, message: str):
        """Extraer información del cliente del mensaje"""
        message_lower = message.lower()
        
        # Detectar nombre (simple)
        if not profile.name and any(word in message_lower for word in ['me llamo', 'mi nombre es', 'soy']):
            # Lógica simple para extraer nombre
            words = message.split()
            for i, word in enumerate(words):
                if word.lower() in ['llamo', 'nombre', 'soy'] and i + 1 < len(words):
                    potential_name = words[i + 1].strip('.,!?')
                    if potential_name[0].isupper() and len(potential_name) > 2:
                        profile.name = potential_name
                        break
        
        # Detectar teléfono
        if not profile.phone:
            import re
            phone_pattern = r'(\+?\d{10,15})'
            phones = re.findall(phone_pattern, message)
            if phones:
                profile.phone = phones[0]
        
        # Detectar email
        if not profile.email:
            email_pattern = r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})'
            emails = re.findall(email_pattern, message)
            if emails:
                profile.email = emails[0]
    
    def add_contextual_tags(self, profile: CustomerProfile, message: str):
        """Agregar tags contextuales basados en el mensaje"""
        message_lower = message.lower()
        
        # Tags por tipo de interés
        interest_tags = {
            'interesado_compra': ['comprar', 'precio', 'costo', 'cuánto', 'valor'],
            'interesado_visita': ['visitar', 'visita', 'conocer', 'ver', 'mostrar'],
            'solicitando_info': ['información', 'detalles', 'especificaciones', 'características'],
            'potencial_cliente': ['interesado', 'cotización', 'presupuesto'],
            'cliente_existente': ['ya compré', 'cliente', 'anteriormente'],
            'solicitando_soporte': ['ayuda', 'problema', 'soporte', 'asistencia'],
            'solicitando_contacto': ['contactar', 'llamar', 'hablar', 'comunicarse']
        }
        
        for tag, keywords in interest_tags.items():
            if any(keyword in message_lower for keyword in keywords):
                if tag not in profile.tags:
                    profile.tags.append(tag)
    
    def get_customer_profile(self, customer_id: str) -> Optional[CustomerProfile]:
        """Obtener perfil de cliente"""
        return self.customer_profiles.get(customer_id)
    
    def get_conversation_summary(self, customer_id: str) -> Dict[str, Any]:
        """
        Obtener resumen de conversación
        
        Args:
            customer_id: ID del cliente
            
        Returns:
            Diccionario con resumen
        """
        messages = self.get_conversation(customer_id)
        profile = self.get_customer_profile(customer_id)
        
        if not messages:
            return {
                'customer_id': customer_id,
                'message_count': 0,
                'last_interaction': None,
                'duration_hours': 0,
                'main_intents': [],
                'customer_name': None
            }
        
        # Calcular duración
        first_message = messages[0].timestamp
        last_message = messages[-1].timestamp
        duration = last_message - first_message
        duration_hours = duration.total_seconds() / 3600
        
        # Contar intents
        intents = [msg.intent for msg in messages if msg.intent]
        intent_counts = {}
        for intent in intents:
            intent_counts[intent] = intent_counts.get(intent, 0) + 1
        
        # Top intents
        main_intents = sorted(intent_counts.items(), key=lambda x: x[1], reverse=True)[:3]
        
        return {
            'customer_id': customer_id,
            'message_count': len(messages),
            'last_interaction': last_message.isoformat(),
            'duration_hours': duration_hours,
            'main_intents': main_intents,
            'customer_name': profile.name if profile else None,
            'customer_tags': profile.tags if profile else [],
            'interaction_count': profile.interaction_count if profile else 0
        }
    
    def search_conversations(self, query: str, customer_id: Optional[str] = None, limit: int = 50) -> List[ConversationMessage]:
        """
        Buscar en conversaciones
        
        Args:
            query: Término de búsqueda
            customer_id: ID específico de cliente (opcional)
            limit: Límite de resultados
            
        Returns:
            Lista de mensajes que coinciden
        """
        query_lower = query.lower()
        results = []
        
        conversations_to_search = [customer_id] if customer_id else self.conversations.keys()
        
        for cid in conversations_to_search:
            if cid not in self.conversations:
                continue
            
            for msg in self.conversations[cid]:
                if query_lower in msg.message.lower():
                    results.append(msg)
        
        # Ordenar por timestamp (más reciente primero)
        results.sort(key=lambda x: x.timestamp, reverse=True)
        
        return results[:limit]
    
    def get_analytics(self, days: int = 30) -> Dict[str, Any]:
        """
        Obtener analíticas de conversaciones
        
        Args:
            days: Días hacia atrás
            
        Returns:
            Diccionario con analíticas
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        
        total_messages = 0
        total_customers = set()
        intent_counts = {}
        daily_messages = {}
        
        for customer_id, messages in self.conversations.items():
            customer_messages = [msg for msg in messages if msg.timestamp >= cutoff_date]
            
            if customer_messages:
                total_customers.add(customer_id)
                total_messages += len(customer_messages)
                
                # Contar intents
                for msg in customer_messages:
                    if msg.intent:
                        intent_counts[msg.intent] = intent_counts.get(msg.intent, 0) + 1
                    
                    # Contar por día
                    day_key = msg.timestamp.strftime('%Y-%m-%d')
                    daily_messages[day_key] = daily_messages.get(day_key, 0) + 1
        
        # Calcular promedios
        avg_messages_per_customer = total_messages / max(1, len(total_customers))
        
        return {
            'period_days': days,
            'total_messages': total_messages,
            'unique_customers': len(total_customers),
            'avg_messages_per_customer': round(avg_messages_per_customer, 2),
            'top_intents': sorted(intent_counts.items(), key=lambda x: x[1], reverse=True)[:5],
            'daily_breakdown': daily_messages,
            'generated_at': datetime.now().isoformat()
        }
    
    def cleanup_old_conversations(self, days: int = 90):
        """
        Limpiar conversaciones antiguas
        
        Args:
            days: Días de antigüedad para eliminar
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        
        customers_to_remove = []
        
        for customer_id, messages in self.conversations.items():
            # Filtrar mensajes recientes
            recent_messages = [msg for msg in messages if msg.timestamp >= cutoff_date]
            
            if recent_messages:
                self.conversations[customer_id] = recent_messages
            else:
                customers_to_remove.append(customer_id)
        
        # Eliminar clientes sin mensajes recientes
        for customer_id in customers_to_remove:
            del self.conversations[customer_id]
            if customer_id in self.customer_profiles:
                del self.customer_profiles[customer_id]
        
        # Guardar cambios
        self.save_conversations()
        self.save_customer_profiles()
        
        print(f"🧹 Limpieza completada. Eliminados {len(customers_to_remove)} clientes antiguos.")

# Función de conveniencia
def create_conversation_manager(storage_path: str = "data/") -> ConversationManager:
    """
    Crear instancia del gestor de conversaciones
    
    Args:
        storage_path: Ruta de almacenamiento
        
    Returns:
        Instancia de ConversationManager
    """
    return ConversationManager(storage_path)
