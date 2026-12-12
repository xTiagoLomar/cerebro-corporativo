"""Funções compartilhadas pelos scripts do Segundo Cérebro (somente biblioteca padrão)."""

from __future__ import annotations

import json
import re
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

MARCADOR = Path(".cerebro") / "config.json"


def utf8_stdio() -> None:
    """Garante UTF-8 na saída (o console do Windows usa cp1252 por padrão)."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def achar_vault(inicio: str | Path | None = None) -> Path | None:
    """Sobe a partir de `inicio` até achar a pasta que contém .cerebro/config.json."""
    atual = Path(inicio or Path.cwd()).resolve()
    for pasta in (atual, *atual.parents):
        if (pasta / MARCADOR).is_file():
            return pasta
    return None


def ler_config(vault: Path) -> dict:
    try:
        return json.loads((vault / MARCADOR).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def salvar_config(vault: Path, config: dict) -> None:
    caminho = vault / MARCADOR
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")


def ler_estado(vault: Path) -> dict:
    try:
        return json.loads((vault / ".cerebro" / "estado.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


_FM = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|\Z)", re.S)


def ler_frontmatter(texto: str) -> tuple[dict, str]:
    """Lê um frontmatter YAML simples (chave: valor) sem dependências externas."""
    m = _FM.match(texto)
    if not m:
        return {}, texto
    dados: dict = {}
    for linha in m.group(1).splitlines():
        if ":" not in linha or linha.lstrip().startswith("#") or linha.startswith(" "):
            continue
        chave, valor = linha.split(":", 1)
        valor = valor.strip().strip('"').strip("'")
        dados[chave.strip()] = valor
    return dados, texto[m.end():]


def frontmatter_de(caminho: Path) -> dict:
    try:
        return ler_frontmatter(caminho.read_text(encoding="utf-8"))[0]
    except OSError:
        return {}


def slug(texto: str, limite: int = 60) -> str:
    texto = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    texto = re.sub(r"[^A-Za-z0-9]+", "-", texto).strip("-").lower()
    return (texto[:limite].rstrip("-")) or "sem-titulo"


def agora() -> datetime:
    return datetime.now()


def rel(vault: Path, caminho: Path) -> str:
    try:
        return caminho.relative_to(vault).as_posix()
    except ValueError:
        return caminho.as_posix()
