"""Carregamento de configuracoes."""

from __future__ import annotations

import json
from pathlib import Path

from news_app.models import Portal


def carregar_portais(caminho: Path) -> list[Portal]:
    """Carrega lista de portais de um JSON."""

    with caminho.open("r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    portais: list[Portal] = []
    for item in dados:
        portais.append(
            Portal(
                id=item["id"],
                nome=item["nome"],
                url=item["url"],
                tipo=item.get("tipo", "portal"),
                api_url=item.get("api_url"),
                rss_url=item.get("rss_url"),
            )
        )

    return portais
