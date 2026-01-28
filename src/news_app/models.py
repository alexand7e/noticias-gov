"""Modelos de dados da coleta."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date


@dataclass(slots=True)
class Portal:
    """Representa um portal de noticias."""

    id: str
    nome: str
    url: str
    tipo: str
    api_url: str | None = None
    rss_url: str | None = None


@dataclass(slots=True)
class Noticia:
    """Representa uma noticia coletada."""

    titulo: str
    url: str
    data_publicacao: date | None
    portal_id: str


@dataclass(slots=True)
class ResultadoPortal:
    """Resultado da coleta por portal."""

    portal: Portal
    noticias: list[Noticia] = field(default_factory=list)
    erro: str | None = None
