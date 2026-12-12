# /// script
# requires-python = ">=3.10"
# dependencies = ["python-pptx>=1.0", "pyyaml>=6.0"]
# ///
"""Gera o .pptx a partir do outline.md + modelo oficial + tema.yaml. Determinístico: 0 tokens de modelo.

O Claude só edita o outline.md; este script faz todo o visual. Regerar o deck inteiro não custa nada.

Uso:
  uv run --script gerar_pptx.py "<pasta-da-entrega ou outline.md>" [--saida "<arquivo.pptx>"]

Formato do outline: veja templates/vault/30-Recursos/catalogo-layouts.md
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
import tempfile
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cerebro_comum import achar_vault, ler_frontmatter, slug, utf8_stdio  # noqa: E402

TEMA_PADRAO = {
    "modelo": "",
    "cores": {"primaria": "#1F3864", "destaque": "#F2A900", "texto": "#222222", "fundo": "#FFFFFF", "suave": "#E7E6E6"},
    "fontes": {"titulo": "Calibri", "corpo": "Calibri"},
    "graficos": {"paleta": ["#1F3864", "#F2A900", "#7A869A", "#4F81BD", "#9BBB59", "#C0504D"]},
    "regras": {"max_bullets": 5, "mostrar_id_no_slide": False, "max_caracteres_titulo": 80},
    "layouts": {},
}

ALIASES = {
    "kpi-destaque": "kpi", "numeros": "kpi",
    "grafico-barras": ("grafico", "barras"), "comparacao": ("grafico", "barras"),
    "grafico-colunas": ("grafico", "colunas"), "grafico-linha": ("grafico", "linha"),
    "grafico-pizza": ("grafico", "pizza"), "duas-colunas": "dois-colunas",
    "timeline": "linha-do-tempo", "fechamento": "encerramento", "titulo": "titulo-apenas",
}
NOMES_LAYOUT = {
    "capa": ["title slide", "slide de título", "capa"],
    "secao": ["section header", "cabeçalho da seção", "seção"],
    "bullets": ["title and content", "título e conteúdo"],
    "dois-colunas": ["two content", "duas partes de conteúdo", "comparison", "comparação"],
    "titulo-apenas": ["title only", "somente título", "apenas título"],
    "branco": ["blank", "em branco"],
}
INDICE_PADRAO = {"capa": 0, "bullets": 1, "secao": 2, "dois-colunas": 3, "titulo-apenas": 5, "branco": 6}
BASE_LAYOUT = {  # layout do segundo cérebro -> layout do modelo usado como base
    "capa": "capa", "secao": "secao", "encerramento": "secao", "bullets": "bullets",
    "dois-colunas": "dois-colunas", "titulo-apenas": "titulo-apenas", "kpi": "titulo-apenas",
    "grafico": "titulo-apenas", "tabela": "titulo-apenas", "linha-do-tempo": "titulo-apenas",
}

RE_SLIDE = re.compile(r"^##\s+(S\d+)\b\s*(?:[·\-–—:|]\s*)?(.*?)\s*(?:\{(.+?)\})?\s*$")


@dataclass
class Slide:
    sid: str
    titulo: str
    layout: str = "bullets"
    opcoes: dict = field(default_factory=dict)
    itens: list = field(default_factory=list)      # (nivel, texto)
    paragrafos: list = field(default_factory=list)
    tabela: list = field(default_factory=list)     # linhas -> células
    colunas: list = field(default_factory=list)    # [(titulo, [(nivel, texto)])]
    notas: list = field(default_factory=list)


# ---------------------------------------------------------------- leitura do outline

def ler_outline(texto: str) -> tuple[dict, list[Slide]]:
    fm, corpo = ler_frontmatter(texto)
    slides: list[Slide] = []
    atual: Slide | None = None
    for linha in corpo.splitlines():
        m = RE_SLIDE.match(linha)
        if m:
            sid, titulo, spec = m.group(1), m.group(2).strip(), (m.group(3) or "")
            layout, opcoes = "bullets", {}
            for parte in re.split(r"[;,]\s*|\s+(?=\w+=)", spec.strip()):
                parte = parte.strip()
                if not parte:
                    continue
                if parte.lower().startswith("layout") and ":" in parte:
                    layout = (parte.split(":", 1)[1].strip().split() or ["bullets"])[0].lower()
                elif "=" in parte:
                    k, v = parte.split("=", 1)
                    opcoes[k.strip().lower()] = v.strip()
            alias = ALIASES.get(layout, layout)
            if isinstance(alias, tuple):
                opcoes.setdefault("tipo", alias[1])
                layout = alias[0]
            else:
                layout = alias
            atual = Slide(sid=sid, titulo=titulo, layout=layout, opcoes=opcoes)
            slides.append(atual)
            continue
        if atual is None or not linha.strip() or linha.strip().startswith("%%"):
            continue
        bruto = linha.rstrip()
        limpo = bruto.strip()
        if limpo.startswith(">"):
            nota = limpo.lstrip("> ").strip()
            atual.notas.append(re.sub(r"^nota\s*:\s*", "", nota, flags=re.I))
        elif limpo.startswith("###"):
            atual.colunas.append((limpo.lstrip("# ").strip(), []))
        elif limpo.startswith("|"):
            celulas = [c.strip() for c in limpo.strip("|").split("|")]
            if not all(re.fullmatch(r":?-{2,}:?", c) for c in celulas if c):
                atual.tabela.append(celulas)
        elif re.match(r"^\s*([-*+]|\d+[.)])\s+", bruto):
            nivel = min(4, (len(bruto) - len(bruto.lstrip(" \t").replace("\t", "    "))) // 2)
            texto = re.sub(r"^\s*([-*+]|\d+[.)])\s+", "", bruto)
            if atual.colunas:
                atual.colunas[-1][1].append((nivel, texto))
            else:
                atual.itens.append((nivel, texto))
        else:
            atual.paragrafos.append(limpo)
    return fm, slides


# ---------------------------------------------------------------- tema e modelo

def carregar_tema(vault: Path | None, fm: dict, pasta: Path) -> dict:
    tema = {k: (dict(v) if isinstance(v, dict) else v) for k, v in TEMA_PADRAO.items()}
    candidatos = []
    if fm.get("tema"):
        candidatos += [pasta / fm["tema"], (vault / fm["tema"]) if vault else None]
    if vault:
        candidatos.append(vault / "30-Recursos" / "modelos-apresentacao" / "tema.yaml")
    for c in candidatos:
        if c and c.is_file():
            dados = yaml.safe_load(c.read_text(encoding="utf-8")) or {}
            for chave, valor in dados.items():
                if isinstance(valor, dict) and isinstance(tema.get(chave), dict):
                    tema[chave].update({k: v for k, v in valor.items() if v not in (None, "")})
                elif valor not in (None, ""):
                    tema[chave] = valor
            tema["_arquivo"] = str(c)
            break
    return tema


def abrir_modelo(tema: dict, vault: Path | None) -> Presentation:
    caminho = tema.get("modelo") or ""
    arquivo = None
    if caminho:
        for base in ([vault] if vault else []) + [Path.cwd()]:
            if (base / caminho).is_file():
                arquivo = base / caminho
                break
        if arquivo is None and Path(caminho).is_file():
            arquivo = Path(caminho)
        if arquivo is None:
            print(f"AVISO: modelo '{caminho}' não encontrado; usando modelo padrão.")
    if arquivo is None:
        # modelo padrão do python-pptx é 4:3; converte para 16:9 esticando as posições na horizontal
        prs = Presentation()
        fator = 13.333 / 10
        prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
        for formas in [prs.slide_master.shapes] + [lay.placeholders for lay in prs.slide_layouts]:
            for sh in formas:
                sppr = getattr(sh._element, "spPr", None)
                if sppr is None or sppr.find(qn("a:xfrm")) is None:
                    continue  # posição herdada do mestre (já ajustado): não escalar duas vezes
                x, y, w, h = sh.left, sh.top, sh.width, sh.height
                if None not in (x, y, w, h):  # grava as 4 medidas juntas (xfrm completo)
                    sh.left, sh.top = Emu(int(x * fator)), Emu(y)
                    sh.width, sh.height = Emu(int(w * fator)), Emu(h)
        return prs
    if arquivo.suffix.lower() == ".potx":  # python-pptx não abre .potx: troca o content-type
        tmp = Path(tempfile.mkdtemp()) / "modelo.pptx"
        with zipfile.ZipFile(arquivo) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                dados = zin.read(item.filename)
                if item.filename == "[Content_Types].xml":
                    dados = dados.replace(b"presentationml.template.main+xml", b"presentationml.presentation.main+xml")
                zout.writestr(item, dados)
        arquivo = tmp
    prs = Presentation(str(arquivo))
    for sld in list(prs.slides._sldIdLst):  # remove slides de exemplo do modelo
        prs.part.drop_rel(sld.rId)
        prs.slides._sldIdLst.remove(sld)
    return prs


def achar_layout(prs: Presentation, tema: dict, nosso: str):
    base = BASE_LAYOUT.get(nosso, "bullets")
    layouts = list(prs.slide_layouts)
    for chave in (nosso, base):
        nome = (tema.get("layouts") or {}).get(chave)
        if nome:
            for lay in layouts:
                if lay.name.strip().lower() == str(nome).strip().lower():
                    return lay
    for lay in layouts:
        if lay.name.strip().lower() in NOMES_LAYOUT.get(base, []):
            return lay
    return layouts[min(INDICE_PADRAO.get(base, 1), len(layouts) - 1)]


def rgb(hexa: str) -> RGBColor:
    return RGBColor.from_string(str(hexa).lstrip("#")[:6].upper())


# ---------------------------------------------------------------- escrita de texto

def escrever(paragrafo, texto: str, tema: dict, tamanho: int | None = None, cor: str | None = None,
             negrito: bool = False, fonte: str | None = None) -> None:
    partes = re.split(r"(\*\*[^*]+\*\*)", texto)
    for parte in partes:
        if not parte:
            continue
        run = paragrafo.add_run()
        forte = parte.startswith("**") and parte.endswith("**")
        run.text = parte[2:-2] if forte else parte
        run.font.bold = True if (forte or negrito) else None
        if tamanho:
            run.font.size = Pt(tamanho)
        if cor:
            run.font.color.rgb = rgb(cor)
        if fonte:
            run.font.name = fonte


def preencher_lista(frame, itens: list, tema: dict, forcar: bool, tamanho: int | None = None) -> None:
    frame.clear()
    fonte = tema["fontes"]["corpo"] if forcar else None
    for i, (nivel, texto) in enumerate(itens):
        p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        p.level = max(0, nivel)
        if nivel < 0:  # cabeçalho (ex.: título de coluna): sem marcador
            ppr = p._p.get_or_add_pPr()
            ppr.set("marL", "0")
            ppr.set("indent", "0")
            ppr.insert(0, ppr.makeelement(qn("a:buNone"), {}))
        escrever(p, texto, tema, tamanho=tamanho, fonte=fonte)


def placeholder(slide, *idxs):
    for ph in slide.placeholders:
        if ph.placeholder_format.idx in idxs:
            return ph
    return None


def corpos(slide) -> list:
    return sorted((ph for ph in slide.placeholders if ph.placeholder_format.idx not in (0,)
                   and ph.placeholder_format.type not in (13, 15, 16)),  # data, rodapé, nº
                  key=lambda ph: (ph.left or 0))


def area_conteudo(prs: Presentation, tema: dict):
    lay = achar_layout(prs, tema, "bullets")
    for ph in lay.placeholders:
        if ph.placeholder_format.idx == 1 and ph.width:
            return ph.left, ph.top, ph.width, ph.height
    w, h = prs.slide_width, prs.slide_height
    return Emu(int(w * 0.05)), Emu(int(h * 0.22)), Emu(int(w * 0.9)), Emu(int(h * 0.68))


def caixa_texto(slide, x, y, w, h, texto: str, tema: dict, tamanho: int, cor: str | None = None,
                negrito: bool = False, alinhamento=PP_ALIGN.LEFT):
    caixa = slide.shapes.add_textbox(x, y, w, h)
    tf = caixa.text_frame
    tf.word_wrap = True
    for i, linha in enumerate(texto.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = alinhamento
        escrever(p, linha, tema, tamanho=tamanho, cor=cor, negrito=negrito, fonte=tema["fontes"]["corpo"])
    return caixa


def numero(valor: str) -> float:
    v = re.sub(r"[^\d,.\-]", "", valor or "")
    if "," in v and "." in v:
        v = v.replace(".", "").replace(",", ".")
    elif "," in v:
        v = v.replace(",", ".")
    try:
        return float(v)
    except ValueError:
        return 0.0


# ---------------------------------------------------------------- renderizadores

def render(prs: Presentation, s: Slide, tema: dict, forcar: bool, avisos: list) -> None:
    slide = prs.slides.add_slide(achar_layout(prs, tema, s.layout))
    cores = tema["cores"]

    if slide.shapes.title is not None:
        slide.shapes.title.text_frame.clear()
        escrever(slide.shapes.title.text_frame.paragraphs[0], s.titulo, tema,
                 cor=cores["primaria"] if forcar else None, fonte=tema["fontes"]["titulo"] if forcar else None)
    elif s.titulo:
        caixa_texto(slide, Inches(0.5), Inches(0.3), prs.slide_width - Inches(1), Inches(1), s.titulo, tema, 28,
                    cores["primaria"], True)

    x, y, w, h = area_conteudo(prs, tema)
    texto_livre = [(0, p) for p in s.paragrafos]

    if s.layout in ("capa", "secao", "encerramento"):
        sub = placeholder(slide, 1, 10, 13)
        conteudo = texto_livre + s.itens
        if sub is not None and conteudo:
            preencher_lista(sub.text_frame, conteudo, tema, forcar)
        elif conteudo:
            caixa_texto(slide, x, y + h // 2, w, Inches(1), "\n".join(t for _, t in conteudo), tema, 18)
    elif s.layout == "dois-colunas":
        colunas = s.colunas or [("", s.itens)]
        alvos = corpos(slide)
        largura = (w - Inches(0.4)) // max(1, len(colunas))
        for i, (titulo_col, itens) in enumerate(colunas[:3]):
            conteudo = ([(-1, f"**{titulo_col}**")] if titulo_col else []) + itens
            if i < len(alvos) and alvos[i].has_text_frame:
                preencher_lista(alvos[i].text_frame, conteudo, tema, forcar)
            else:
                caixa_texto(slide, x + i * (largura + Inches(0.4)), y, largura, h,
                            "\n".join(("" if n < 0 else "• " if n == 0 else "   – ") + t for n, t in conteudo),
                            tema, 16)
    elif s.layout == "kpi":
        kpis = [(t.split("|", 1)[0].strip(), t.split("|", 1)[1].strip() if "|" in t else "") for _, t in s.itens]
        n = max(1, len(kpis))
        largura = (w - Inches(0.3) * (n - 1)) // n
        for i, (valor, rotulo) in enumerate(kpis):
            cx = x + i * (largura + Inches(0.3))
            barra = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx, y + Inches(0.4), largura, Inches(0.08))
            barra.fill.solid(); barra.fill.fore_color.rgb = rgb(cores["destaque"]); barra.line.fill.background()
            caixa_texto(slide, cx, y + Inches(0.6), largura, Inches(1.2), valor, tema, 44, cores["primaria"], True,
                        PP_ALIGN.CENTER)
            caixa_texto(slide, cx, y + Inches(1.9), largura, Inches(1), rotulo, tema, 16, cores["texto"],
                        alinhamento=PP_ALIGN.CENTER)
        if texto_livre:
            caixa_texto(slide, x, y + h - Inches(0.8), w, Inches(0.6), " ".join(t for _, t in texto_livre), tema, 14)
    elif s.layout == "grafico":
        if len(s.tabela) < 2:
            avisos.append(f"{s.sid}: layout gráfico sem tabela de dados")
        else:
            cab, linhas = s.tabela[0], s.tabela[1:]
            dados = CategoryChartData()
            dados.categories = [l[0] for l in linhas]
            for j, serie in enumerate(cab[1:], 1):
                dados.add_series(serie, [numero(l[j]) if j < len(l) else 0 for l in linhas])
            tipo = {"barras": XL_CHART_TYPE.BAR_CLUSTERED, "colunas": XL_CHART_TYPE.COLUMN_CLUSTERED,
                    "linha": XL_CHART_TYPE.LINE_MARKERS, "pizza": XL_CHART_TYPE.PIE}.get(
                        s.opcoes.get("tipo", "colunas"), XL_CHART_TYPE.COLUMN_CLUSTERED)
            altura = h - (Inches(0.6) if texto_livre else 0)
            grafico = slide.shapes.add_chart(tipo, x, y, w, altura, dados).chart
            paleta = tema["graficos"]["paleta"]
            grafico.has_title = False
            grafico.has_legend = len(cab) > 2 or tipo == XL_CHART_TYPE.PIE
            if grafico.has_legend:
                grafico.legend.position = XL_LEGEND_POSITION.BOTTOM
                grafico.legend.include_in_layout = False
            plot = grafico.plots[0]
            plot.has_data_labels = True
            plot.data_labels.font.size = Pt(12)
            if tipo == XL_CHART_TYPE.PIE:
                plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
                for k, ponto in enumerate(plot.series[0].points):
                    ponto.format.fill.solid(); ponto.format.fill.fore_color.rgb = rgb(paleta[k % len(paleta)])
            else:
                for k, serie in enumerate(plot.series):
                    if tipo == XL_CHART_TYPE.LINE_MARKERS:
                        serie.format.line.color.rgb = rgb(paleta[k % len(paleta)])
                    else:
                        serie.format.fill.solid(); serie.format.fill.fore_color.rgb = rgb(paleta[k % len(paleta)])
            if texto_livre:
                caixa_texto(slide, x, y + altura + Inches(0.1), w, Inches(0.5), " ".join(t for _, t in texto_livre),
                            tema, 11, "#666666")
    elif s.layout == "tabela":
        if not s.tabela:
            avisos.append(f"{s.sid}: layout tabela sem tabela")
        else:
            nl, nc = len(s.tabela), max(len(l) for l in s.tabela)
            tabela = slide.shapes.add_table(nl, nc, x, y, w, min(h, Inches(0.45) * nl)).table
            for i, linha in enumerate(s.tabela):
                for j in range(nc):
                    cel = tabela.cell(i, j)
                    cel.text_frame.clear()
                    escrever(cel.text_frame.paragraphs[0], linha[j] if j < len(linha) else "", tema, tamanho=14,
                             cor="#FFFFFF" if i == 0 else cores["texto"], negrito=i == 0, fonte=tema["fontes"]["corpo"])
                    if i == 0:
                        cel.fill.solid(); cel.fill.fore_color.rgb = rgb(cores["primaria"])
            if nc > 5:
                avisos.append(f"{s.sid}: tabela com {nc} colunas (considere um gráfico)")
    elif s.layout == "linha-do-tempo":
        marcos = [(t.split("|", 1)[0].strip(), t.split("|", 1)[1].strip() if "|" in t else "") for _, t in s.itens]
        meio = y + h // 2
        linha = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x, meio, x + w, meio)
        linha.line.color.rgb = rgb(cores["suave"]); linha.line.width = Pt(3)
        n = max(1, len(marcos))
        passo = w // n
        for i, (quando, oque) in enumerate(marcos):
            cx = x + passo * i + passo // 2
            r = Inches(0.18)
            bola = slide.shapes.add_shape(MSO_SHAPE.OVAL, cx - r, meio - r, 2 * r, 2 * r)
            bola.fill.solid(); bola.fill.fore_color.rgb = rgb(cores["primaria"] if i % 2 == 0 else cores["destaque"])
            bola.line.fill.background()
            caixa_texto(slide, cx - passo // 2, meio - Inches(1.1), passo, Inches(0.7), quando, tema, 16,
                        cores["primaria"], True, PP_ALIGN.CENTER)
            caixa_texto(slide, cx - passo // 2, meio + Inches(0.35), passo, Inches(1.5), oque, tema, 13,
                        cores["texto"], alinhamento=PP_ALIGN.CENTER)
    else:  # bullets / titulo-apenas
        conteudo = texto_livre + s.itens
        corpo = placeholder(slide, 1) or (corpos(slide)[0] if corpos(slide) else None)
        if conteudo:
            if corpo is not None and corpo.has_text_frame:
                preencher_lista(corpo.text_frame, conteudo, tema, forcar)
            else:
                caixa_texto(slide, x, y, w, h, "\n".join(("• " if n == 0 else "   – ") + t for n, t in conteudo),
                            tema, 18)
        topo = [t for n, t in s.itens if n == 0]
        if len(topo) > int(tema["regras"].get("max_bullets", 5)):
            avisos.append(f"{s.sid}: {len(topo)} bullets (máximo do tema: {tema['regras']['max_bullets']})")

    # remove placeholders vazios que sobraram (evita "Clique para adicionar texto")
    for ph in list(slide.placeholders):
        if ph.has_text_frame and not ph.text_frame.text.strip() and ph.placeholder_format.idx != 0:
            ph._element.getparent().remove(ph._element)

    if len(s.titulo) > int(tema["regras"].get("max_caracteres_titulo", 80)):
        avisos.append(f"{s.sid}: título com {len(s.titulo)} caracteres")
    slide.notes_slide.notes_text_frame.text = f"[{s.sid}] " + " ".join(s.notas)
    if tema["regras"].get("mostrar_id_no_slide"):
        caixa_texto(slide, prs.slide_width - Inches(0.9), prs.slide_height - Inches(0.4), Inches(0.8),
                    Inches(0.3), s.sid, tema, 8, "#999999", alinhamento=PP_ALIGN.RIGHT)


# ---------------------------------------------------------------- principal

def main() -> None:
    utf8_stdio()
    ap = argparse.ArgumentParser()
    ap.add_argument("alvo", help="pasta da entrega ou caminho do outline.md")
    ap.add_argument("--saida")
    a = ap.parse_args()

    alvo = Path(a.alvo).resolve()
    outline = alvo / "outline.md" if alvo.is_dir() else alvo
    if not outline.is_file():
        sys.exit(f"outline.md não encontrado em {alvo}")
    pasta = outline.parent
    vault = achar_vault(pasta)
    fm, slides = ler_outline(outline.read_text(encoding="utf-8"))
    if not slides:
        sys.exit("Nenhum slide encontrado (use títulos '## S01 · Título {layout: ...}').")

    ids = [s.sid for s in slides]
    avisos = [f"ID repetido: {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]

    tema = carregar_tema(vault, fm, pasta)
    prs = abrir_modelo(tema, vault)
    forcar = not (tema.get("modelo") and "_arquivo" in tema) or bool(tema.get("forcar_fontes"))
    for s in slides:
        render(prs, s, tema, forcar, avisos)

    saida = Path(a.saida) if a.saida else pasta / f"{slug(fm.get('titulo') or pasta.name, 50)}.pptx"
    try:
        prs.save(str(saida))
    except PermissionError:
        sys.exit(f"Não consegui salvar {saida.name}: feche o arquivo no PowerPoint e rode de novo.")

    v1 = pasta / "outline-v1.md"
    if not v1.exists():
        shutil.copy2(outline, v1)

    print(f"OK: {saida.name} · {len(slides)} slides · tema: {Path(tema.get('_arquivo', 'padrão')).name}")
    for aviso in avisos:
        print(f"AVISO: {aviso}")


if __name__ == "__main__":
    main()
