"""Extracao de noticias a partir do HTML."""

from __future__ import annotations

import json
import re
import unicodedata
from datetime import date
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup, Tag
from dateutil import parser as date_parser

from news_app.models import Noticia, Portal

_REGEX_DATA_NUMERICA = re.compile(r"\b(\d{1,2})[./-](\d{1,2})[./-](\d{2,4})\b")
_REGEX_DATA_URL = re.compile(r"/(20\d{2})/(\d{1,2})/(\d{1,2})/")


def extrair_noticias(html: str, portal: Portal, data_alvo: date) -> list[Noticia]:
    """Extrai noticias do HTML com heuristicas genericas."""

    soup = BeautifulSoup(html, "html.parser")
    noticias_semarh = _extrair_noticias_semarh(soup, portal, data_alvo)
    if noticias_semarh:
        return _deduplicar(noticias_semarh)

    noticias_php = _extrair_noticias_php_list(soup, portal, data_alvo)
    if noticias_php:
        return _deduplicar(noticias_php)

    candidatos = _buscar_blocos(soup)
    noticias: list[Noticia] = []

    for bloco in candidatos:
        link_tag = bloco.find("a", href=True)
        if not link_tag:
            continue

        titulo = _extrair_titulo(bloco, link_tag)
        if not titulo:
            continue

        url = urljoin(portal.url, link_tag.get("href", "").strip())
        data_publicacao = _extrair_data(bloco, url)
        if data_publicacao != data_alvo:
            continue

        noticias.append(
            Noticia(
                titulo=titulo,
                url=url,
                data_publicacao=data_publicacao,
                portal_id=portal.id,
            )
        )

    return _deduplicar(noticias)


def _extrair_noticias_php_list(
    soup: BeautifulSoup,
    portal: Portal,
    data_alvo: date,
) -> list[Noticia]:
    container = soup.find(id="noticias")
    if not container:
        return []

    noticias: list[Noticia] = []
    for span in container.find_all("span"):
        texto = span.get_text(" ", strip=True)
        data_publicacao = _parse_data(texto)
        link_tag = span.find("a", href=True)
        if not link_tag:
            continue

        titulo = link_tag.get_text(strip=True)
        if not titulo or data_publicacao != data_alvo:
            continue

        noticias.append(
            Noticia(
                titulo=titulo,
                url=urljoin(portal.url, link_tag.get("href", "").strip()),
                data_publicacao=data_publicacao,
                portal_id=portal.id,
            )
        )

    return noticias


def _extrair_noticias_semarh(
    soup: BeautifulSoup,
    portal: Portal,
    data_alvo: date,
) -> list[Noticia]:
    if "semarh.pi.gov.br" not in portal.url:
        return []

    noticias: list[Noticia] = []
    for link in soup.find_all("a", href=True):
        href = link.get("href", "")
        if not href.startswith("/noticias/"):
            continue

        titulo_tag = link.find("div", class_=lambda c: c and "font-semibold" in c)
        if titulo_tag:
            titulo = titulo_tag.get_text(strip=True)
        else:
            texto = link.get_text(" ", strip=True)
            titulo = texto.split("Publicado em")[0].strip()

        data_publicacao = _parse_data(link.get_text(" ", strip=True))
        if not titulo or data_publicacao != data_alvo:
            continue

        noticias.append(
            Noticia(
                titulo=titulo,
                url=urljoin(portal.url, href),
                data_publicacao=data_publicacao,
                portal_id=portal.id,
            )
        )

    return noticias


def extrair_noticias_api(json_texto: str, portal: Portal, data_alvo: date) -> list[Noticia]:
    """Extrai noticias a partir de JSON de API (WordPress)."""

    try:
        dados = json.loads(json_texto)
    except json.JSONDecodeError:
        return []
    if not isinstance(dados, list):
        return []

    noticias: list[Noticia] = []
    for item in dados:
        titulo_html = item.get("title", {}).get("rendered", "")
        if "<" in titulo_html or "&" in titulo_html:
            titulo = BeautifulSoup(titulo_html, "html.parser").get_text(strip=True)
        else:
            titulo = titulo_html.strip()
        url = item.get("link", "")
        data_raw = item.get("date") or item.get("date_gmt", "")
        data_publicacao = _parse_data(data_raw)
        if not titulo or not url or data_publicacao != data_alvo:
            continue
        noticias.append(
            Noticia(
                titulo=titulo,
                url=url,
                data_publicacao=data_publicacao,
                portal_id=portal.id,
            )
        )
    return _deduplicar(noticias)


def extrair_noticias_rss(xml_texto: str, portal: Portal, data_alvo: date) -> list[Noticia]:
    """Extrai noticias a partir de RSS/Atom."""

    soup = BeautifulSoup(xml_texto, "xml")
    noticias: list[Noticia] = []
    for item in soup.find_all("item"):
        titulo = item.title.get_text(strip=True) if item.title else ""
        url = item.link.get_text(strip=True) if item.link else ""
        data_raw = item.pubDate.get_text(strip=True) if item.pubDate else ""
        data_publicacao = _parse_data(data_raw)
        if not titulo or not url or data_publicacao != data_alvo:
            continue
        noticias.append(
            Noticia(
                titulo=titulo,
                url=url,
                data_publicacao=data_publicacao,
                portal_id=portal.id,
            )
        )
    return _deduplicar(noticias)


def _buscar_blocos(soup: BeautifulSoup) -> list[Tag]:
    blocos = soup.find_all(
        ["article", "div", "li"],
        class_=lambda c: c
        and any(chave in c.lower() for chave in ["noticia", "news", "post", "card"]),
    )
    if blocos:
        return blocos

    return soup.find_all("article")


def _extrair_titulo(bloco: Tag, link_tag: Tag) -> str:
    titulo = link_tag.get_text(strip=True)
    if titulo:
        return titulo

    for tag in ["h1", "h2", "h3"]:
        heading = bloco.find(tag)
        if heading:
            texto = heading.get_text(strip=True)
            if texto:
                return texto
    return ""


def _extrair_data(bloco: Tag, url: str) -> date | None:
    time_tag = bloco.find("time")
    if time_tag:
        texto = time_tag.get("datetime") or time_tag.get_text(" ", strip=True)
        data = _parse_data(texto)
        if data:
            return data

    data_class = bloco.find(
        ["span", "div", "p"],
        class_=lambda c: c and any(chave in c.lower() for chave in ["data", "date"]),
    )
    if data_class:
        data = _parse_data(data_class.get_text(" ", strip=True))
        if data:
            return data

    texto_bloco = bloco.get_text(" ", strip=True)
    data = _parse_data(texto_bloco)
    if data:
        return data

    return _parse_data_url(url)


def _parse_data(texto: str) -> date | None:
    if not texto:
        return None

    match = _REGEX_DATA_NUMERICA.search(texto)
    if match:
        dia, mes, ano = match.groups()
        ano_int = int(ano)
        if ano_int < 100:
            ano_int += 2000
        return date(int(ano_int), int(mes), int(dia))

    texto_norm = _normalizar(texto)
    match = re.search(r"\b(\d{1,2})\s+de\s+([a-z]+)\s+de\s+(\d{4})\b", texto_norm)
    if match:
        dia, mes_nome, ano = match.groups()
        mes = _mes_numero(mes_nome)
        if mes:
            return date(int(ano), mes, int(dia))

    try:
        data = date_parser.parse(texto, dayfirst=True, fuzzy=True)
        return data.date()
    except (ValueError, OverflowError):
        return None


def _parse_data_url(url: str) -> date | None:
    match = _REGEX_DATA_URL.search(url)
    if not match:
        return None
    ano, mes, dia = match.groups()
    return date(int(ano), int(mes), int(dia))


def _normalizar(texto: str) -> str:
    texto = texto.lower()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(ch for ch in texto if unicodedata.category(ch) != "Mn")
    return texto


def _mes_numero(mes_nome: str) -> int | None:
    meses = {
        "janeiro": 1,
        "fevereiro": 2,
        "marco": 3,
        "abril": 4,
        "maio": 5,
        "junho": 6,
        "julho": 7,
        "agosto": 8,
        "setembro": 9,
        "outubro": 10,
        "novembro": 11,
        "dezembro": 12,
    }
    return meses.get(mes_nome)


def _deduplicar(noticias: list[Noticia]) -> list[Noticia]:
    vistos: set[tuple[str, str]] = set()
    unicas: list[Noticia] = []
    for noticia in noticias:
        chave = (noticia.titulo.lower(), urlparse(noticia.url).path)
        if chave in vistos:
            continue
        vistos.add(chave)
        unicas.append(noticia)
    return unicas
