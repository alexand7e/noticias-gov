"""Geracao de alertas da coleta."""

from __future__ import annotations

from news_app.models import ResultadoPortal


def gerar_alertas(resultados: list[ResultadoPortal]) -> dict[str, list[dict[str, str]]]:
    """Retorna alertas de erro e de ausencia de noticias."""

    com_erro: list[dict[str, str]] = []
    sem_noticias: list[dict[str, str]] = []

    for resultado in resultados:
        portal = resultado.portal
        if resultado.erro:
            com_erro.append({"id": portal.id, "nome": portal.nome, "erro": resultado.erro})
            continue

        if not resultado.noticias:
            sem_noticias.append({"id": portal.id, "nome": portal.nome})

    return {
        "erros": com_erro,
        "sem_noticias": sem_noticias,
    }


def resumo_console(alertas: dict[str, list[dict[str, str]]]) -> list[str]:
    """Monta mensagens de alerta para console."""

    mensagens: list[str] = []
    if alertas["erros"]:
        ids = ", ".join(alerta["id"] for alerta in alertas["erros"])
        mensagens.append(f"Portais com erro: {ids}")

    if alertas["sem_noticias"]:
        ids = ", ".join(alerta["id"] for alerta in alertas["sem_noticias"])
        mensagens.append(f"Portais sem noticias: {ids}")

    return mensagens
