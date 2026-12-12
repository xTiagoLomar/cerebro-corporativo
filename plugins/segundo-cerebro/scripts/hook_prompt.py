# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Hook UserPromptSubmit: captura ditados, notas e ajustes SEM enviar ao modelo (0 tokens).

Gatilhos (no início da mensagem, sem diferenciar maiúsculas):
  ditado: <texto>              -> 00-Inbox/ditados/<data>.md
  ditado projeto Alfa: <texto> -> idem, já marcado com o projeto
  nota: <texto>                -> idem (sinônimo)
  ajuste S05: <texto>          -> fila de ajustes da entrega ativa
  ajuste: <texto>              -> fila de ajustes (sem slide definido)

Qualquer outra mensagem segue normalmente para o Claude.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cerebro_comum import achar_vault, agora, ler_estado, rel, slug, utf8_stdio  # noqa: E402

SEP = r"\s*[:.,;\-–—]\s*"
RE_DITADO = re.compile(
    rf"^\s*(?:ditado|nota)(?:\s+(?:do\s+|de\s+)?projeto\s+(?P<projeto>[^:.,;\n]+?))?{SEP}(?P<texto>.+)$",
    re.I | re.S,
)
# "ajuste S05, ..." aceita qualquer separador; "ajuste: ..." (sem slide) exige dois-pontos,
# para não capturar frases normais como "Ajuste, por favor, ...".
RE_AJUSTE = re.compile(
    rf"^\s*ajustes?(?:\s+(?:no\s+|do\s+)?(?:slide\s+)?(?P<slide>s\s*\d{{1,3}}|\d{{1,3}}){SEP}|\s*:\s*)(?P<texto>.+)$",
    re.I | re.S,
)


def bloquear(motivo: str) -> None:
    print(json.dumps({"decision": "block", "reason": motivo}, ensure_ascii=False))
    sys.exit(0)


def salvar_ditado(vault: Path, texto: str, projeto: str | None) -> Path:
    momento = agora()
    pasta = vault / "00-Inbox" / "ditados"
    pasta.mkdir(parents=True, exist_ok=True)
    nome = momento.strftime("%Y-%m-%d-%H%M%S")
    if projeto:
        nome += "-" + slug(projeto, 30)
    arquivo = pasta / f"{nome}.md"
    fm = [
        "---",
        "tipo: ditado",
        f"data: {momento.strftime('%Y-%m-%d %H:%M')}",
        f"projeto: {projeto.strip() if projeto else ''}",
        "status: pendente",
        "---",
        "",
    ]
    arquivo.write_text("\n".join(fm) + texto.strip() + "\n", encoding="utf-8")
    return arquivo


def salvar_ajuste(vault: Path, texto: str, slide: str | None) -> Path:
    estado = ler_estado(vault)
    entrega = estado.get("entrega_ativa")
    if entrega and (vault / entrega).is_dir():
        fila = vault / entrega / "ajustes-pendentes.md"
    else:
        fila = vault / "00-Inbox" / "ajustes-pendentes.md"
    if not fila.exists():
        fila.parent.mkdir(parents=True, exist_ok=True)
        fila.write_text("# Ajustes pendentes\n\n", encoding="utf-8")
    alvo = ""
    if slide:
        numero = int(re.sub(r"\D", "", slide))
        alvo = f"S{numero:02d}: "
    linha = f"- [ ] {alvo}{' '.join(texto.split())} _(ditado {agora().strftime('%d/%m %H:%M')})_\n"
    with fila.open("a", encoding="utf-8") as f:
        f.write(linha)
    return fila


def main() -> None:
    utf8_stdio()
    try:
        dados = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        sys.exit(0)
    prompt = dados.get("prompt") or ""
    vault = achar_vault(dados.get("cwd"))
    if not vault or not prompt.strip():
        sys.exit(0)

    m = RE_DITADO.match(prompt)
    if m and m.group("texto").strip():
        arquivo = salvar_ditado(vault, m.group("texto"), m.group("projeto"))
        bloquear(f"✔ Ditado salvo em {rel(vault, arquivo)} (sem consumir tokens). "
                 "Ele será organizado quando você pedir para processar o Inbox.")

    m = RE_AJUSTE.match(prompt)
    if m and m.group("texto").strip():
        fila = salvar_ajuste(vault, m.group("texto"), m.group("slide"))
        bloquear(f"✔ Ajuste anotado em {rel(vault, fila)} (sem consumir tokens). "
                 "Quando terminar a revisão, peça: \"aplicar os ajustes\".")

    sys.exit(0)


if __name__ == "__main__":
    main()
