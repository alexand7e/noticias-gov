"""Orquestracao da coleta."""

from __future__ import annotations

import logging
from datetime import date

from news_app.http import HttpConfig, obter_html
from news_app.models import Portal, ResultadoPortal
from news_app.parser import extrair_noticias, extrair_noticias_api, extrair_noticias_rss


def coletar_portal(portal: Portal, data_alvo: date) -> ResultadoPortal:
    """Coleta noticias de um portal especifico."""

    try:
        if portal.api_url:
            texto = obter_html(portal.api_url, HttpConfig())
            noticias = extrair_noticias_api(texto, portal, data_alvo)
        elif portal.rss_url:
            texto = obter_html(portal.rss_url, HttpConfig())
            noticias = extrair_noticias_rss(texto, portal, data_alvo)
        else:
            html = obter_html(portal.url, HttpConfig())
            noticias = extrair_noticias(html, portal, data_alvo)
        logging.info("Portal %s: %s noticias", portal.id, len(noticias))
        return ResultadoPortal(portal=portal, noticias=noticias)
    except Exception as exc:  # noqa: BLE001 - fluxo principal precisa manter resiliencia
        logging.exception("Erro ao coletar %s", portal.id)
        return ResultadoPortal(portal=portal, noticias=[], erro=str(exc))


def coletar_todos(portais: list[Portal], data_alvo: date) -> list[ResultadoPortal]:
    """Coleta noticias de todos os portais."""

    return [coletar_portal(portal, data_alvo) for portal in portais]
