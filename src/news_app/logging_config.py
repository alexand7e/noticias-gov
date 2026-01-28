"""Configuracao de logging."""

from __future__ import annotations

import logging
from pathlib import Path


def configurar_logging(log_dir: Path) -> None:
    """Configura logging para console e arquivo."""

    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / "coleta.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(log_path, encoding="utf-8"),
        ],
    )
