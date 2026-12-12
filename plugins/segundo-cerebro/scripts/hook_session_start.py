# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Hook SessionStart: mostra um resumo curto do vault ao abrir a sessão (gerado por script, 0 tokens de modelo)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cerebro_comum import achar_vault, frontmatter_de, ler_config, utf8_stdio  # noqa: E402


def contar_inbox(vault: Path) -> tuple[int, int]:
    inbox = vault / "00-Inbox"
    if not inbox.is_dir():
        return 0, 0
    ditados = 0
    outros = 0
    for item in inbox.rglob("*"):
        if not item.is_file() or "_preparado" in item.parts or item.name.startswith("."):
            continue
        if item.name == "ajustes-pendentes.md":
            continue
        if item.parent.name == "ditados":
            if frontmatter_de(item).get("status", "pendente") == "pendente":
                ditados += 1
        else:
            outros += 1
    return ditados, outros


def retros_pendentes(vault: Path) -> list[str]:
    nomes = []
    for outline in (vault / "10-Projetos").glob("*/entregas/*/outline.md"):
        fm = frontmatter_de(outline)
        if fm.get("status") == "final" and fm.get("retro", "pendente") != "feita":
            nomes.append(fm.get("titulo") or outline.parent.name)
    return nomes


def ajustes_pendentes(vault: Path) -> int:
    total = 0
    for fila in vault.glob("**/ajustes-pendentes.md"):
        try:
            total += fila.read_text(encoding="utf-8").count("- [ ]")
        except OSError:
            pass
    return total


def main() -> None:
    utf8_stdio()
    try:
        dados = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        dados = {}
    vault = achar_vault(dados.get("cwd"))
    if not vault:
        sys.exit(0)

    config = ler_config(vault)
    ditados, outros = contar_inbox(vault)
    retros = retros_pendentes(vault)
    ajustes = ajustes_pendentes(vault)

    partes = []
    if ditados:
        partes.append(f"{ditados} ditado(s) a organizar")
    if outros:
        partes.append(f"{outros} arquivo(s) no Inbox")
    if ajustes:
        partes.append(f"{ajustes} ajuste(s) na fila")
    if retros:
        partes.append(f"retro pendente: {', '.join(retros[:3])}")

    status = " · ".join(partes) if partes else "tudo em dia"
    contexto = f"Segundo cérebro ativo neste vault. Status: {status}."

    saida: dict = {
        "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": contexto},
    }
    if config.get("modo", "iniciante") != "experiente" or partes:
        dica = " Diga o que precisa ou digite /cerebro para ver o menu." if config.get("modo", "iniciante") == "iniciante" else ""
        saida["systemMessage"] = f"🧠 Segundo cérebro · {status}.{dica}"
    print(json.dumps(saida, ensure_ascii=False))


if __name__ == "__main__":
    main()
