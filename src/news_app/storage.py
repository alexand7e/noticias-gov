"""Persistencia da coleta em JSON."""

from __future__ import annotations

import json
from datetime import date, datetime
from pathlib import Path

from news_app.models import ResultadoPortal


def salvar_json(
    resultados: list[ResultadoPortal],
    data_alvo: date,
    data_dir: Path,
    alertas: dict[str, list[dict[str, str]]],
) -> Path:
    """Salva resultados em JSON e retorna o caminho."""

    data_dir.mkdir(parents=True, exist_ok=True)
    nome_arquivo = f"coleta_{data_alvo.isoformat()}.json"
    caminho = data_dir / nome_arquivo

    payload = {
        "data_execucao": datetime.now().isoformat(timespec="seconds"),
        "data_alvo": data_alvo.isoformat(),
        "portais": _serializar_resultados(resultados),
        "alertas": alertas,
    }

    with caminho.open("w", encoding="utf-8") as arquivo:
        json.dump(payload, arquivo, ensure_ascii=False, indent=2)

    return caminho


def _serializar_resultados(resultados: list[ResultadoPortal]) -> list[dict[str, object]]:
    portais_serializados: list[dict[str, object]] = []
    for resultado in resultados:
        portal = resultado.portal
        noticias_serializadas = [
            {
                "titulo": noticia.titulo,
                "url": noticia.url,
                "data_publicacao": noticia.data_publicacao.isoformat()
                if noticia.data_publicacao
                else None,
                "portal_id": noticia.portal_id,
            }
            for noticia in resultado.noticias
        ]

        portais_serializados.append(
            {
                "portal": {
                    "id": portal.id,
                    "nome": portal.nome,
                    "url": portal.url,
                    "tipo": portal.tipo,
                },
                "noticias": noticias_serializadas,
                "erro": resultado.erro,
            }
        )

    return portais_serializados
