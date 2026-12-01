"""Herramienta que consulta las políticas internas (la escribe el equipo)."""

from typing import Annotated

from pydantic import Field

from src.reposicion.config import get_settings
from src.reposicion.contratos import (
    ErrorHerramienta,
    RespuestaPoliticas,
    ResultadoConsulta,
)
from src.reposicion.herramientas import herramienta_tipada
from src.reposicion.rag import consultar_politicas, contar_fragmentos
from src.reposicion.servicios import obtener_coleccion

# Su código aquí: agreguen a `Field` el largo mínimo (3) y máximo (200).
Consulta = Annotated[
    str,
    Field(
        min_length=3,
        max_length=200,
        description="Texto de la consulta sobre políticas de abastecimiento.",
    ),
]


@herramienta_tipada  # Ya viene decorada: no la quiten.
def buscar_politicas(
    consultas: Annotated[list[Consulta], Field(min_length=1, max_length=5)],
) -> RespuestaPoliticas | ErrorHerramienta:
    """Busca políticas."""

    settings = get_settings()
    coleccion = obtener_coleccion()

    if contar_fragmentos(coleccion) == 0:
        return ErrorHerramienta(
            tipo="sin_resultados",
            mensaje=(
                "La base de políticas está vacía: hay que "
                "ingerir los documentos antes de consultar."
            ),
        )

    resultados = []
    sin_politica = []

    for consulta in consultas:
        fragmentos = consultar_politicas(
            coleccion,
            consulta,
            distancia_maxima=settings.distancia_maxima,
        )

        resultados.append(
            ResultadoConsulta(
                consulta=consulta,
                fragmentos=fragmentos,
            )
        )

        if not fragmentos:
            sin_politica.append(consulta)

    if sin_politica:
        mensaje = (
            "Sin política relevante para: "
            + "; ".join(sin_politica)
            + ". No inventen una regla."
        )
    else:
        mensaje = "Todas las consultas encontraron políticas."

    return RespuestaPoliticas(
        resultados=resultados,
        mensaje=mensaje,
    )
