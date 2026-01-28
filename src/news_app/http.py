"""Camada simples de HTTP."""

from __future__ import annotations

import logging
from dataclasses import dataclass

import requests

from news_app.config import USER_AGENT


@dataclass(slots=True)
class HttpConfig:
    """Configuracao de HTTP."""

    timeout_seconds: int = 20


def obter_html(url: str, http_config: HttpConfig | None = None) -> str:
    """Baixa HTML de uma URL."""

    config = http_config or HttpConfig()
    headers = {"User-Agent": USER_AGENT}
    logging.info("Baixando HTML: %s", url)
    response = requests.get(url, headers=headers, timeout=config.timeout_seconds)
    response.raise_for_status()
    return response.text
