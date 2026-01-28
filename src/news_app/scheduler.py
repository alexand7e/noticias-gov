"""Agendamento simples de execucao diaria."""

from __future__ import annotations

import logging
import time
from datetime import date, timedelta

import schedule

from news_app.runner import executar_coleta


def iniciar_agendamento(hora: str) -> None:
    """Inicia o loop de agendamento diario."""

    logging.info("Agendamento diario configurado para %s", hora)
    schedule.every().day.at(hora).do(_executar_coleta_ontem)

    while True:
        schedule.run_pending()
        time.sleep(1)


def _executar_coleta_ontem() -> None:
    data_alvo = date.today() - timedelta(days=1)
    executar_coleta(data_alvo)
