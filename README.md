# Noticias Gov PI

App Python para coletar noticias diarias de portais do Governo do Piaui. A coleta
sempre busca as noticias do dia anterior para manter consistencia.

## Estrutura

- `src/news_app/`: codigo principal (modular e limpo)
- `config/portais.json`: lista de portais monitorados (suporta `api_url`/`rss_url`)
- `data/`: saida com JSON da coleta (gerado em runtime)
- `logs/`: logs da execucao (gerado em runtime)

## Instalacao

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Execucao

Coleta unica (data alvo opcional):

```bash
python -m news_app run --data 2026-01-26
```

Sem data informada, o app coleta o dia anterior automaticamente.

Agendamento diario as 08:00:

```bash
python -m news_app schedule --hora 08:00
```

## Saida

Cada execucao gera um JSON em `data/` com:

- data de execucao
- data alvo
- resultados por portal
- status de erro e ausencia de noticias

## Lint

```bash
ruff check .
ruff format .
```
