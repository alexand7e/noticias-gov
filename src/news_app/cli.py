"""CLI do coletor."""

from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from news_app.config import DEFAULT_HORA_AGENDAMENTO
from news_app.runner import executar_coleta
from news_app.scheduler import iniciar_agendamento


def main() -> None:
    """Ponto de entrada do CLI."""

    parser = argparse.ArgumentParser(description="Coletor diario de noticias")
    subparsers = parser.add_subparsers(dest="comando", required=True)

    run_parser = subparsers.add_parser("run", help="Executa a coleta uma vez")
    run_parser.add_argument("--data", help="Data alvo no formato YYYY-MM-DD")
    run_parser.add_argument("--portais", help="Caminho para portais.json")
    run_parser.add_argument("--saida", help="Diretorio para JSONs de coleta")
    run_parser.add_argument("--logs", help="Diretorio para logs")

    schedule_parser = subparsers.add_parser("schedule", help="Agendamento diario")
    schedule_parser.add_argument(
        "--hora",
        default=DEFAULT_HORA_AGENDAMENTO,
        help="Horario do agendamento (HH:MM)",
    )

    args = parser.parse_args()
    if args.comando == "run":
        data_alvo = _parse_data(args.data) if args.data else None
        portais_path = Path(args.portais) if args.portais else None
        saida = Path(args.saida) if args.saida else None
        logs = Path(args.logs) if args.logs else None
        executar_coleta(data_alvo, portais_path, saida, logs)
        return

    iniciar_agendamento(args.hora)


def _parse_data(valor: str) -> date:
    try:
        return date.fromisoformat(valor)
    except ValueError as exc:
        raise SystemExit("Data invalida. Use YYYY-MM-DD.") from exc
