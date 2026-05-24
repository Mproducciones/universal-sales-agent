"""
Universal Sales Agent - Demo interactivo
Corre este script para mostrar el agente en accion.
Ideal para grabar el video de postulacion.

Uso:
    python demo.py              # demo con inputs pre-definidos
    python demo.py --live       # chat en vivo contigo mismo
    python demo.py --industry automotive|real_estate|restaurant
"""

import sys
import time
import os
import argparse

# Agrega el directorio raiz al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

RESET  = "\033[0m"
BOLD   = "\033[1m"
CYAN   = "\033[96m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
WHITE  = "\033[97m"
DIM    = "\033[2m"


def print_slow(text: str, delay: float = 0.018, color: str = ""):
    """Imprime texto caracter a caracter, como si el agente estuviera escribiendo."""
    print(color, end="", flush=True)
    for char in text:
        print(char, end="", flush=True)
        time.sleep(delay)
    print(RESET)


def print_header():
    print(f"\n{BOLD}{WHITE}{'='*60}{RESET}")
    print(f"{BOLD}{CYAN}   Universal Sales Agent — Demo en vivo{RESET}")
    print(f"{BOLD}{WHITE}{'='*60}{RESET}")
    print(f"{DIM}   Agente IA configurable para PYMEs latinoamericanas{RESET}")
    print(f"{BOLD}{WHITE}{'='*60}{RESET}\n")


def print_customer(msg: str):
    print(f"\n{BOLD}{YELLOW}  Cliente:{RESET}  {msg}")


def print_agent(name: str, msg: str, typing_delay: float = 0.015):
    print(f"\n{BOLD}{GREEN}  {name}:{RESET}   ", end="")
    print_slow(msg, delay=typing_delay, color=WHITE)


def print_meta(intent: str, suggestions: list):
    if suggestions:
        print(f"\n{DIM}  [Sugerencias: {' | '.join(suggestions)}]{RESET}")


def run_demo_script(agent, industry: str):
    """Ejecuta un demo con conversacion pre-definida por industria."""

    name = agent.get_agent_info().get("name", "Sofia")
    biz  = agent.get_business_info().get("name", "la empresa")

    scripts = {
        "automotive": [
            ("Hola, quiero saber si tienen el Toyota RAV4 disponible",),
            ("Cuanto sale el RAV4 nuevo?",),
            ("Tienen financiamiento? No tengo todo el plata de una",),
            ("Me gustaria hacer un test drive este sabado",),
            ("Perfecto, mi nombre es Carlos y mi celular es +56 9 1234 5678",),
        ],
        "real_estate": [
            ("Hola, busco departamento en Providencia de 2 dormitorios",),
            ("Cual es el precio aproximado?",),
            ("Podria ver alguno esta semana?",),
            ("Hay posibilidad de dividendo en cuotas?",),
        ],
        "restaurant": [
            ("Hola, tienen mesa para 4 personas el viernes a las 21h?",),
            ("Tienen opciones vegetarianas?",),
            ("Hacen delivery tambien?",),
            ("Perfecto, me reservas la mesa. Soy Maria, cel +56 9 9876 5432",),
        ],
    }

    chosen = scripts.get(industry, scripts["automotive"])

    print(f"\n{DIM}  [Negocio configurado: {biz} | Industria: {industry}]{RESET}")
    print(f"{DIM}  [LLM: {'Groq (Llama 3)' if agent._groq_client else 'Reglas (agrega GROQ_API_KEY para IA real)'}]{RESET}\n")
    time.sleep(1)

    customer_id = "demo_cliente_001"

    # Saludo inicial del agente
    greeting = agent.generate_greeting(customer_id, is_returning=False)
    print_agent(name, greeting, typing_delay=0.012)
    time.sleep(0.8)

    for turn in chosen:
        msg = turn[0]
        time.sleep(0.5)
        print_customer(msg)

        # Simular "escribiendo..."
        print(f"\n{DIM}  {name} esta escribiendo...{RESET}", end="\r")
        time.sleep(0.6)

        response = agent.process_message(msg, customer_id)
        print(" " * 40, end="\r")  # limpia el "escribiendo..."
        print_agent(name, response["text"], typing_delay=0.013)
        print_meta(response["intent"], response.get("suggestions", []))
        time.sleep(0.4)

    print(f"\n{BOLD}{WHITE}{'='*60}{RESET}")
    print(f"{DIM}  Demo completado. El agente mantuvo contexto de toda la conversacion.")
    stats = agent.get_business_stats()
    print(f"  Mensajes procesados: {stats['total_messages']} | Clientes: {stats['total_customers']}")
    print(f"{BOLD}{WHITE}{'='*60}{RESET}\n")


def run_live_chat(agent):
    """Chat en vivo — el usuario escribe y el agente responde."""
    name = agent.get_agent_info().get("name", "Sofia")
    customer_id = "demo_live"

    print(f"\n{DIM}  Modo chat en vivo. Escribe 'salir' para terminar.{RESET}\n")

    greeting = agent.generate_greeting(customer_id)
    print_agent(name, greeting)

    while True:
        try:
            user_input = input(f"\n{BOLD}{YELLOW}  Tu:{RESET}  ").strip()
        except (KeyboardInterrupt, EOFError):
            print(f"\n{DIM}  Hasta luego!{RESET}\n")
            break

        if user_input.lower() in ("salir", "exit", "quit", "bye"):
            response = agent.process_message("chao", customer_id)
            print_agent(name, response["text"])
            break

        if not user_input:
            continue

        print(f"\n{DIM}  {name} esta escribiendo...{RESET}", end="\r")
        time.sleep(0.4)
        response = agent.process_message(user_input, customer_id)
        print(" " * 40, end="\r")
        print_agent(name, response["text"])
        print_meta(response["intent"], response.get("suggestions", []))


def main():
    parser = argparse.ArgumentParser(description="Universal Sales Agent — Demo")
    parser.add_argument("--live", action="store_true", help="Chat en vivo contigo mismo")
    parser.add_argument(
        "--industry",
        choices=["automotive", "real_estate", "restaurant"],
        default="automotive",
        help="Industria para el demo pre-definido",
    )
    args = parser.parse_args()

    print_header()

    # Cargar agente
    try:
        from core.agent import UniversalSalesAgent
        from dotenv import load_dotenv
        load_dotenv()
        agent = UniversalSalesAgent(config_path="config/")
    except Exception as e:
        print(f"\n[ERROR] No se pudo inicializar el agente: {e}")
        print("Asegurate de correr este script desde la raiz del proyecto.")
        sys.exit(1)

    if args.live:
        run_live_chat(agent)
    else:
        run_demo_script(agent, args.industry)


if __name__ == "__main__":
    main()
