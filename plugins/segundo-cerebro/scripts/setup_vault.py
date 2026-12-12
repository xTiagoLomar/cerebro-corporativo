# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Cria (ou completa) um vault de Segundo Cérebro a partir do modelo do plugin.

Uso:
  uv run --script setup_vault.py --destino "<pasta>" --nome "Ana" --area "Consultoria" \
      --trabalhos "status report, proposta comercial"

Nunca sobrescreve arquivos existentes (use --forcar para isso).
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cerebro_comum import agora, ler_config, salvar_config, utf8_stdio  # noqa: E402

PLUGIN = Path(__file__).resolve().parent.parent
MODELO = PLUGIN / "templates" / "vault"
VERSAO = "0.1.0"

PASTAS = [
    "00-Inbox/ditados",
    "00-Inbox/importar",
    "01-Guia",
    "10-Projetos",
    "20-Areas",
    "30-Recursos/modelos-apresentacao",
    "30-Recursos/estruturas-narrativas",
    "40-Arquivo/importados",
    "40-Arquivo/transcricoes",
    "90-Meta",
    "_templates",
    ".cerebro",
]

TEXTO = {".md", ".json", ".yaml", ".yml", ".txt"}


def main() -> None:
    utf8_stdio()
    ap = argparse.ArgumentParser()
    ap.add_argument("--destino", required=True)
    ap.add_argument("--nome", default="")
    ap.add_argument("--area", default="")
    ap.add_argument("--trabalhos", default="")
    ap.add_argument("--forcar", action="store_true")
    a = ap.parse_args()

    destino = Path(a.destino).resolve()
    destino.mkdir(parents=True, exist_ok=True)
    hoje = agora().strftime("%Y-%m-%d")
    trocas = {
        "{{NOME}}": a.nome or "você",
        "{{AREA}}": a.area or "não informada",
        "{{TRABALHOS}}": a.trabalhos or "não informados",
        "{{DATA}}": hoje,
    }

    for pasta in PASTAS:
        (destino / pasta).mkdir(parents=True, exist_ok=True)

    criados, mantidos = [], []
    for origem in sorted(MODELO.rglob("*")):
        if not origem.is_file():
            continue
        relativo = origem.relative_to(MODELO)
        alvo = destino / relativo
        if alvo.exists() and not a.forcar:
            mantidos.append(relativo.as_posix())
            continue
        alvo.parent.mkdir(parents=True, exist_ok=True)
        if origem.suffix.lower() in TEXTO and relativo.parts[0] != "_templates":
            conteudo = origem.read_text(encoding="utf-8")
            for chave, valor in trocas.items():
                conteudo = conteudo.replace(chave, valor)
            alvo.write_text(conteudo, encoding="utf-8")
        else:
            shutil.copy2(origem, alvo)
        criados.append(relativo.as_posix())

    config = ler_config(destino)
    config.update({
        "versao_plugin": VERSAO,
        "nome": a.nome or config.get("nome", ""),
        "area": a.area or config.get("area", ""),
        "trabalhos": [t.strip() for t in a.trabalhos.split(",") if t.strip()] or config.get("trabalhos", []),
        "modo": config.get("modo", "iniciante"),
        "entregas_concluidas": config.get("entregas_concluidas", 0),
        "criado_em": config.get("criado_em", hoje),
    })
    salvar_config(destino, config)

    print(f"Vault pronto em: {destino}")
    print(f"Arquivos criados: {len(criados)} | já existiam (mantidos): {len(mantidos)}")
    if not shutil.which("uv"):
        print("AVISO: 'uv' não encontrado no PATH. Os scripts e hooks dependem dele.")


if __name__ == "__main__":
    main()
