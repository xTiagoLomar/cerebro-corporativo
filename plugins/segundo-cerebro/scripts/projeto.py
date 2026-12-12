# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Operações de projeto e entrega feitas por script (sem gastar tokens do modelo).

Subcomandos:
  novo-projeto      --nome "Alfa" [--cliente "Cliente X"] [--objetivo "..."]
  nova-entrega      --projeto "PRJ-alfa" --titulo "Status dezembro" [--estrutura status-report] [--publico diretoria]
  ativar-entrega    --entrega "10-Projetos/PRJ-alfa/entregas/2026-12-12-status-dezembro"
  finalizar-entrega [--entrega ...]   (marca status: final e retro: pendente)
  marcar-retro      [--entrega ...]   (marca retro: feita e conta a entrega)
  listar            (projetos e entregas, em texto compacto)

Todos aceitam --vault (padrão: pasta atual ou acima).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cerebro_comum import (  # noqa: E402
    achar_vault, agora, frontmatter_de, ler_config, ler_estado, rel, salvar_config, slug, utf8_stdio,
)


def salvar_estado(vault: Path, estado: dict) -> None:
    caminho = vault / ".cerebro" / "estado.json"
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(estado, ensure_ascii=False, indent=2), encoding="utf-8")


def modelo(vault: Path, nome: str) -> str:
    caminho = vault / "_templates" / nome
    return caminho.read_text(encoding="utf-8") if caminho.exists() else ""


def preencher(texto: str, valores: dict) -> str:
    for chave, valor in valores.items():
        texto = texto.replace("{{" + chave + "}}", valor)
    return texto


def definir_fm(caminho: Path, **campos: str) -> None:
    """Altera (ou inclui) campos no frontmatter de um arquivo."""
    texto = caminho.read_text(encoding="utf-8")
    m = re.match(r"\A---\s*\n(.*?)\n---\s*\n", texto, re.S)
    if not m:
        cabeca = "\n".join(f"{k}: {v}" for k, v in campos.items())
        caminho.write_text(f"---\n{cabeca}\n---\n" + texto, encoding="utf-8")
        return
    linhas = m.group(1).splitlines()
    for chave, valor in campos.items():
        padrao = re.compile(rf"^{re.escape(chave)}\s*:")
        for i, linha in enumerate(linhas):
            if padrao.match(linha):
                linhas[i] = f"{chave}: {valor}"
                break
        else:
            linhas.append(f"{chave}: {valor}")
    caminho.write_text("---\n" + "\n".join(linhas) + "\n---\n" + texto[m.end():], encoding="utf-8")


def achar_projeto(vault: Path, nome: str) -> Path:
    base = vault / "10-Projetos"
    direto = base / nome
    if direto.is_dir():
        return direto
    alvo = slug(nome.removeprefix("PRJ-"))
    for pasta in base.iterdir() if base.is_dir() else []:
        if pasta.is_dir() and alvo in slug(pasta.name):
            return pasta
    sys.exit(f"Projeto não encontrado: {nome}. Use 'listar' para ver os projetos.")


def entrega_alvo(vault: Path, informada: str | None) -> Path:
    caminho = informada or ler_estado(vault).get("entrega_ativa")
    if not caminho:
        sys.exit("Nenhuma entrega informada e nenhuma entrega ativa.")
    pasta = (vault / caminho) if not Path(caminho).is_absolute() else Path(caminho)
    if not (pasta / "outline.md").exists():
        sys.exit(f"Entrega sem outline.md: {caminho}")
    return pasta


def cmd_novo_projeto(vault: Path, a: argparse.Namespace) -> None:
    pasta = vault / "10-Projetos" / f"PRJ-{slug(a.nome, 40)}"
    if pasta.exists():
        print(f"Projeto já existe: {rel(vault, pasta)}")
        return
    for sub in ("reunioes", "entregas", "documentos"):
        (pasta / sub).mkdir(parents=True, exist_ok=True)
    valores = {"PROJETO": a.nome, "CLIENTE": a.cliente or "", "OBJETIVO": a.objetivo or "",
               "DATA": agora().strftime("%Y-%m-%d")}
    (pasta / "_resumo.md").write_text(preencher(modelo(vault, "projeto-resumo.md"), valores), encoding="utf-8")
    (pasta / "decisoes.md").write_text(preencher(modelo(vault, "decisoes.md"), valores), encoding="utf-8")
    print(f"Projeto criado: {rel(vault, pasta)}")


def cmd_nova_entrega(vault: Path, a: argparse.Namespace) -> None:
    projeto = achar_projeto(vault, a.projeto)
    nome = f"{agora().strftime('%Y-%m-%d')}-{slug(a.titulo, 40)}"
    pasta = projeto / "entregas" / nome
    pasta.mkdir(parents=True, exist_ok=True)
    outline = pasta / "outline.md"
    if not outline.exists():
        valores = {"TITULO": a.titulo, "PROJETO": projeto.name, "ESTRUTURA": a.estrutura or "",
                   "PUBLICO": a.publico or "", "DATA": agora().strftime("%Y-%m-%d")}
        outline.write_text(preencher(modelo(vault, "outline.md"), valores), encoding="utf-8")
    (pasta / "changelog.md").write_text(f"# Changelog · {a.titulo}\n\n", encoding="utf-8") \
        if not (pasta / "changelog.md").exists() else None
    estado = ler_estado(vault)
    estado["entrega_ativa"] = rel(vault, pasta)
    salvar_estado(vault, estado)
    print(f"Entrega criada e ativada: {rel(vault, pasta)}")


def cmd_ativar(vault: Path, a: argparse.Namespace) -> None:
    pasta = entrega_alvo(vault, a.entrega)
    estado = ler_estado(vault)
    estado["entrega_ativa"] = rel(vault, pasta)
    salvar_estado(vault, estado)
    print(f"Entrega ativa: {rel(vault, pasta)}")


def cmd_finalizar(vault: Path, a: argparse.Namespace) -> None:
    pasta = entrega_alvo(vault, a.entrega)
    definir_fm(pasta / "outline.md", status="final", retro="pendente",
               finalizada_em=agora().strftime("%Y-%m-%d"))
    print(f"Entrega finalizada (retro pendente): {rel(vault, pasta)}")


def cmd_marcar_retro(vault: Path, a: argparse.Namespace) -> None:
    pasta = entrega_alvo(vault, a.entrega)
    definir_fm(pasta / "outline.md", retro="feita")
    config = ler_config(vault)
    config["entregas_concluidas"] = int(config.get("entregas_concluidas", 0)) + 1
    if config["entregas_concluidas"] >= 3 and config.get("modo") == "iniciante" and not config.get("modo_fixo"):
        config["modo"] = "experiente"
        print("Modo experiente ativado (dicas reduzidas). Para voltar: peça 'modo iniciante'.")
    salvar_config(vault, config)
    estado = ler_estado(vault)
    if estado.get("entrega_ativa") == rel(vault, pasta):
        estado.pop("entrega_ativa")
        salvar_estado(vault, estado)
    print(f"Retro registrada: {rel(vault, pasta)}")


def cmd_listar(vault: Path, _a: argparse.Namespace) -> None:
    ativa = ler_estado(vault).get("entrega_ativa")
    base = vault / "10-Projetos"
    for projeto in sorted(p for p in base.iterdir() if p.is_dir()) if base.is_dir() else []:
        fm = frontmatter_de(projeto / "_resumo.md")
        print(f"{projeto.name} | status: {fm.get('status', '?')} | cliente: {fm.get('cliente', '')}")
        for outline in sorted((projeto / "entregas").glob("*/outline.md")):
            efm = frontmatter_de(outline)
            marca = " (ATIVA)" if rel(vault, outline.parent) == ativa else ""
            print(f"   - {outline.parent.name} | {efm.get('status', 'rascunho')} | retro: {efm.get('retro', '-')}{marca}")


def main() -> None:
    utf8_stdio()
    ap = argparse.ArgumentParser()
    ap.add_argument("--vault")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("novo-projeto"); p.add_argument("--nome", required=True)
    p.add_argument("--cliente"); p.add_argument("--objetivo")
    p = sub.add_parser("nova-entrega"); p.add_argument("--projeto", required=True)
    p.add_argument("--titulo", required=True); p.add_argument("--estrutura"); p.add_argument("--publico")
    for nome in ("ativar-entrega", "finalizar-entrega", "marcar-retro"):
        sub.add_parser(nome).add_argument("--entrega")
    sub.add_parser("listar")
    a = ap.parse_args()

    vault = achar_vault(a.vault)
    if not vault:
        sys.exit("Esta pasta não é um segundo cérebro (falta .cerebro/config.json).")
    {
        "novo-projeto": cmd_novo_projeto, "nova-entrega": cmd_nova_entrega,
        "ativar-entrega": cmd_ativar, "finalizar-entrega": cmd_finalizar,
        "marcar-retro": cmd_marcar_retro, "listar": cmd_listar,
    }[a.cmd](vault, a)


if __name__ == "__main__":
    main()
