"""Fluxo principal de coleta."""

from __future__ import annotations

import logging
from datetime import date, timedelta
from pathlib import Path

from news_app.alerts import gerar_alertas, resumo_console
from news_app.collector import coletar_todos
from news_app.config import DEFAULT_DATA_DIR, DEFAULT_LOG_DIR, DEFAULT_PORTAIS_PATH
from news_app.config_loader import carregar_portais
from news_app.logging_config import configurar_logging
from news_app.storage import salvar_json


def executar_coleta(
    data_alvo: date | None = None,
    portais_path: Path | None = None,
    data_dir: Path | None = None,
    log_dir: Path | None = None,
) -> Path:
    """Executa a coleta e retorna o caminho do JSON gerado."""

    data_alvo = data_alvo or (date.today() - timedelta(days=1))
    portais_path = portais_path or DEFAULT_PORTAIS_PATH
    data_dir = data_dir or DEFAULT_DATA_DIR
    log_dir = log_dir or DEFAULT_LOG_DIR

    configurar_logging(log_dir)
    logging.info("Coletando noticias do dia %s", data_alvo.isoformat())

    portais = carregar_portais(portais_path)
    resultados = coletar_todos(portais, data_alvo)
    alertas = gerar_alertas(resultados)

    for mensagem in resumo_console(alertas):
        logging.warning(mensagem)

    caminho = salvar_json(resultados, data_alvo, data_dir, alertas)
    logging.info("JSON salvo em %s", caminho)
    return caminho
