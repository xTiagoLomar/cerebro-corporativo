# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Gera 90-Meta/_indice.md: um mapa curto do vault, lido no início das tarefas (camada 0).

Mantém só o essencial (nome, status, cliente, 1 linha de resumo) para custar poucos tokens.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cerebro_comum import achar_vault, agora, frontmatter_de, ler_frontmatter, rel, utf8_stdio  # noqa: E402


def primeira_linha(caminho: Path) -> str:
    try:
        _, corpo = ler_frontmatter(caminho.read_text(encoding="utf-8"))
    except OSError:
        return ""
    for linha in corpo.splitlines():
        linha = linha.strip()
        if linha and not linha.startswith(("#", ">", "|", "-", "%%", "<!--")):
            return linha[:140]
    return ""


def main() -> None:
    utf8_stdio()
    ap = argparse.ArgumentParser()
    ap.add_argument("--vault")
    a = ap.parse_args()
    vault = achar_vault(a.vault)
    if not vault:
        sys.exit("Esta pasta não é um segundo cérebro.")

    linhas = [
        "---", "tipo: indice", f"atualizado: {agora().strftime('%Y-%m-%d %H:%M')}", "---", "",
        "# Índice do segundo cérebro",
        "> Gerado automaticamente. Não edite à mão: rode gerar_indice.py.", "",
        "## Projetos ativos",
    ]
    arquivados = []
    base = vault / "10-Projetos"
    for projeto in sorted(p for p in base.iterdir() if p.is_dir()) if base.is_dir() else []:
        resumo = projeto / "_resumo.md"
        fm = frontmatter_de(resumo)
        entregas = len(list((projeto / "entregas").glob("*/outline.md")))
        linha = (f"- **{projeto.name}** · {fm.get('status', '?')} · cliente: {fm.get('cliente', '-')} · "
                 f"{entregas} entrega(s) · {primeira_linha(resumo)}")
        (arquivados if fm.get("status") in {"encerrado", "arquivado"} else linhas).append(linha)
    if arquivados:
        linhas += ["", "## Projetos encerrados", *arquivados]

    linhas += ["", "## Áreas e clientes"]
    for nota in sorted((vault / "20-Areas").glob("*.md")):
        linhas.append(f"- [[{nota.stem}]] · {primeira_linha(nota)}")

    linhas += ["", "## Recursos"]
    modelos = vault / "30-Recursos" / "modelos-apresentacao"
    for arq in sorted(modelos.glob("*")) if modelos.is_dir() else []:
        if arq.suffix.lower() in {".pptx", ".potx", ".yaml", ".yml"}:
            linhas.append(f"- modelo: {rel(vault, arq)}")
    for arq in sorted((vault / "30-Recursos" / "estruturas-narrativas").glob("*.md")):
        linhas.append(f"- estrutura narrativa: {arq.stem}")

    (vault / "90-Meta").mkdir(exist_ok=True)
    (vault / "90-Meta" / "_indice.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"Índice atualizado: 90-Meta/_indice.md ({len(linhas)} linhas)")


if __name__ == "__main__":
    main()
