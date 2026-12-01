"""El agente de logística alimentaria (lo escribe el equipo)."""

from typing import Any

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain.agents.structured_output import ToolStrategy
from langchain_core.language_models.chat_models import BaseChatModel

from src.reposicion.aprobacion import crear_checkpointer
from src.reposicion.contratos import RespuestaAgente
from src.reposicion.herramienta_orden import registrar_orden_reposicion
from src.reposicion.herramienta_politicas import buscar_politicas
from src.reposicion.herramienta_proveedores import buscar_proveedores
from src.reposicion.herramienta_reservas import consultar_reservas
from src.reposicion.instrucciones import construir_instrucciones
from src.reposicion.modelos_llm import crear_modelo_chat


def crear_agente(
    modelo: BaseChatModel | None = None,
    checkpointer: Any = None,
) -> Any:
    """Crea el agente con sus herramientas y aprobación humana."""

    if modelo is None:
        modelo = crear_modelo_chat()

    if checkpointer is None:
        checkpointer = crear_checkpointer()

    aprobacion_pilar = HumanInTheLoopMiddleware(
        interrupt_on={
            "registrar_orden_reposicion": {
                "allowed_decisions": ["edit", "reject"],
                "description": (
                    "Pilar debe elegir el proveedor antes de enviar "
                    "la solicitud a compras. Puede seleccionar un "
                    "proveedor y ajustar la cantidad, o rechazar "
                    "la solicitud indicando el motivo."
                ),
            }
        }
    )

    agente = create_agent(
        model=modelo,
        tools=[
            consultar_reservas,
            buscar_politicas,
            buscar_proveedores,
            registrar_orden_reposicion,
        ],
        system_prompt=construir_instrucciones(),
        response_format=ToolStrategy(RespuestaAgente),
        middleware=[aprobacion_pilar],
        checkpointer=checkpointer,
    )

    return agente
