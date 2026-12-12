# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Prepara os dados da retro de uma entrega (0 tokens): compara outline-v1.md com outline.md
slide a slide e resume o changelog. Gera retro-dados.md na pasta da entrega.

Uso:
  uv run --script retro_dados.py [--entrega "10-Projetos/PRJ-x/entregas/<pasta>"]
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cerebro_comum import achar_vault, ler_estado, ler_frontmatter, rel, utf8_stdio  # noqa: E402

RE_SLIDE = re.compile(r"^##\s+(S\d+)\b(.*)$", re.M)


def slides(texto: str) -> dict[str, str]:
    _, corpo = ler_frontmatter(texto)
    partes = RE_SLIDE.split(corpo)
    resultado = {}
    for i in range(1, len(partes) - 2, 3):
        resultado[partes[i]] = (partes[i + 1] + partes[i + 2]).strip()
    return resultado


def main() -> None:
    utf8_stdio()
    ap = argparse.ArgumentParser()
    ap.add_argument("--entrega")
    ap.add_argument("--vault")
    a = ap.parse_args()
    vault = achar_vault(a.vault)
    if not vault:
        sys.exit("Esta pasta não é um segundo cérebro.")
    caminho = a.entrega or ler_estado(vault).get("entrega_ativa")
    if not caminho:
        sys.exit("Informe --entrega (nenhuma entrega ativa).")
    pasta = vault / caminho
    final = pasta / "outline.md"
    v1 = pasta / "outline-v1.md"
    if not final.exists():
        sys.exit(f"Sem outline.md em {caminho}")

    s_final = slides(final.read_text(encoding="utf-8"))
    s_v1 = slides(v1.read_text(encoding="utf-8")) if v1.exists() else {}

    novos = [s for s in s_final if s not in s_v1]
    removidos = [s for s in s_v1 if s not in s_final]
    alterados = []
    for sid, texto in s_final.items():
        if sid in s_v1 and s_v1[sid] != texto:
            razao = difflib.SequenceMatcher(None, s_v1[sid], texto).ratio()
            alterados.append((sid, round((1 - razao) * 100)))
    alterados.sort(key=lambda x: -x[1])

    changelog = pasta / "changelog.md"
    texto_cl = changelog.read_text(encoding="utf-8") if changelog.exists() else ""
    rodadas = len(re.findall(r"^##\s", texto_cl, re.M))
    itens = len(re.findall(r"^\s*-\s", texto_cl, re.M))

    saida = [
        "---", "tipo: retro-dados", "---", "",
        f"# Dados da retro · {pasta.name}", "",
        f"- Rodadas de ajuste: **{rodadas}** · itens alterados no changelog: **{itens}**",
        f"- Slides: {len(s_v1)} na v1 → {len(s_final)} na final",
        f"- Novos: {', '.join(novos) or '-'} · Removidos: {', '.join(removidos) or '-'}",
        "- Mais alterados: " + (", ".join(f"{s} ({p}%)" for s, p in alterados[:6]) or "-"),
        "",
        "## Diferenças por slide (v1 → final)",
    ]
    if not v1.exists():
        saida.append("_Sem outline-v1.md: não foi possível comparar._")
    for sid, _ in alterados:
        diff = difflib.unified_diff(s_v1[sid].splitlines(), s_final[sid].splitlines(), lineterm="", n=0)
        linhas = [l for l in diff if not l.startswith(("---", "+++", "@@"))]
        saida += ["", f"### {sid}", "```diff", *linhas[:30], "```"]
    for sid in removidos:
        saida += ["", f"### {sid} (removido)", "> " + s_v1[sid].splitlines()[0][:120] if s_v1[sid] else ""]

    (pasta / "retro-dados.md").write_text("\n".join(saida) + "\n", encoding="utf-8")
    print(f"Dados da retro salvos em {rel(vault, pasta / 'retro-dados.md')} "
          f"({rodadas} rodadas, {len(alterados)} slides alterados)")


if __name__ == "__main__":
    main()
