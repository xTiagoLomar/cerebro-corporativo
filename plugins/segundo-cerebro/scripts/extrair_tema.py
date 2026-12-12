# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Extrai cores, fontes e layouts de um modelo .pptx/.potx e gera um tema.yaml (0 tokens de modelo).

Uso:
  uv run --script extrair_tema.py "<modelo.potx>" [--saida "<tema.yaml>"]
"""

from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cerebro_comum import achar_vault, rel, utf8_stdio  # noqa: E402

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
}

# Nomes de layout comuns (PT e EN) -> layout do segundo cérebro
SUGESTOES = {
    "capa": ["title slide", "slide de título", "título", "capa"],
    "secao": ["section header", "cabeçalho da seção", "seção"],
    "bullets": ["title and content", "título e conteúdo"],
    "dois-colunas": ["two content", "duas partes de conteúdo", "comparison", "comparação"],
    "titulo-apenas": ["title only", "somente título", "apenas título"],
    "branco": ["blank", "em branco"],
}


def cor(elemento: ET.Element | None) -> str | None:
    if elemento is None:
        return None
    srgb = elemento.find("a:srgbClr", NS)
    if srgb is not None:
        return "#" + srgb.get("val", "000000").upper()
    sys_clr = elemento.find("a:sysClr", NS)
    if sys_clr is not None:
        return "#" + sys_clr.get("lastClr", "000000").upper()
    return None


def main() -> None:
    utf8_stdio()
    ap = argparse.ArgumentParser()
    ap.add_argument("modelo")
    ap.add_argument("--saida")
    a = ap.parse_args()

    modelo = Path(a.modelo).resolve()
    with zipfile.ZipFile(modelo) as z:
        temas = sorted(n for n in z.namelist() if re.fullmatch(r"ppt/theme/theme\d+\.xml", n))
        if not temas:
            sys.exit("Nenhum tema encontrado no arquivo.")
        tema = ET.fromstring(z.read(temas[0]))
        layouts = []
        for nome in sorted(n for n in z.namelist() if re.fullmatch(r"ppt/slideLayouts/slideLayout\d+\.xml", n)):
            raiz = ET.fromstring(z.read(nome))
            csld = raiz.find("p:cSld", NS)
            numero = int(re.search(r"(\d+)\.xml$", nome).group(1))
            layouts.append((numero, csld.get("name", f"Layout {numero}") if csld is not None else f"Layout {numero}"))
    layouts.sort()

    esquema = tema.find(".//a:clrScheme", NS)
    cores = {}
    if esquema is not None:
        for chave in ("dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4", "accent5", "accent6"):
            valor = cor(esquema.find(f"a:{chave}", NS))
            if valor:
                cores[chave] = valor
    fontes = tema.find(".//a:fontScheme", NS)
    titulo = fontes.find("a:majorFont/a:latin", NS).get("typeface") if fontes is not None else "Calibri"
    corpo = fontes.find("a:minorFont/a:latin", NS).get("typeface") if fontes is not None else "Calibri"

    vault = achar_vault(modelo.parent)
    caminho_modelo = rel(vault, modelo) if vault else modelo.as_posix()

    nomes = [n for _, n in layouts]
    mapa = {}
    for nosso, candidatos in SUGESTOES.items():
        for n in nomes:
            if n.lower() in candidatos:
                mapa[nosso] = n
                break

    acentos = [cores.get(f"accent{i}") for i in range(1, 7) if cores.get(f"accent{i}")]
    linhas = [
        "# Tema gerado a partir do modelo oficial. Lido pelo gerador de PPTX (não pelo Claude).",
        f'modelo: "{caminho_modelo}"',
        "cores:",
        f'  primaria: "{cores.get("accent1", cores.get("dk2", "#1F3864"))}"',
        f'  destaque: "{cores.get("accent2", "#F2A900")}"',
        f'  texto: "{cores.get("dk1", "#222222")}"',
        f'  fundo: "{cores.get("lt1", "#FFFFFF")}"',
        f'  suave: "{cores.get("lt2", "#E7E6E6")}"',
        "fontes:",
        f'  titulo: "{titulo}"',
        f'  corpo: "{corpo}"',
        "graficos:",
        "  paleta: [" + ", ".join(f'"{c}"' for c in (acentos or ["#1F3864", "#F2A900", "#7A869A"])) + "]",
        "regras:",
        "  max_bullets: 5",
        "  mostrar_id_no_slide: false",
        "# Layouts do modelo (nome exato) usados para cada layout do segundo cérebro:",
        "layouts:",
    ]
    for nosso in SUGESTOES:
        linhas.append(f'  {nosso}: "{mapa.get(nosso, "")}"')
    linhas.append("# Layouts disponíveis no modelo:")
    for numero, nome in layouts:
        linhas.append(f"#   {numero}: {nome}")

    saida = Path(a.saida) if a.saida else modelo.with_name("tema.yaml")
    saida.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"Tema salvo em {saida}")
    print(f"Cores: {len(cores)} | Fontes: {titulo} / {corpo} | Layouts no modelo: {len(layouts)}")
    faltando = [k for k in SUGESTOES if k not in mapa]
    if faltando:
        print("Layouts sem correspondência automática (revise em tema.yaml): " + ", ".join(faltando))


if __name__ == "__main__":
    main()
