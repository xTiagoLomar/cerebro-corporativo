# /// script
# requires-python = ">=3.10"
# dependencies = ["markitdown[pdf,docx,pptx,xlsx,xls,outlook]", "python-pptx>=1.0"]
# ///
"""Prepara materiais de 00-Inbox/importar para o segundo cérebro (0 tokens de modelo).

- Descompacta .zip (ex.: exportação de dados do claude.ai)
- Quebra conversations.json em 1 arquivo .md por conversa, ENXUTO:
  mensagens do usuário inteiras, respostas intermediárias do Claude cortadas,
  última resposta e versão final de cada artefato preservadas
- Converte projects.json em pastas por projeto (descrição, instruções e documentos)
- Converte PDF/DOCX/PPTX/XLSX/e-mails para Markdown (markitdown)
- Extrai a ESTRUTURA de apresentações .pptx (títulos, layouts, nº de bullets)
- Gera _preparado/lista.md para a pessoa escolher o que importar

Uso:
  uv run --script importar_preparar.py [--origem "00-Inbox/importar"]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cerebro_comum import achar_vault, rel, slug, utf8_stdio  # noqa: E402

DOCS = {".pdf", ".docx", ".doc", ".xlsx", ".xls", ".csv", ".html", ".htm", ".msg", ".epub", ".pptx"}
TEXTO = {".md", ".txt"}
LIM_HUMANO = 4000
LIM_ASSISTENTE_MEIO = 400
LIM_ASSISTENTE_FINAL = 6000
LIM_ARTEFATO = 8000
LIM_ANEXO = 1500


def tokens(texto: str) -> int:
    return max(1, len(texto) // 4)


def cortar(texto: str, limite: int) -> str:
    texto = (texto or "").strip()
    if len(texto) <= limite:
        return texto
    return texto[:limite].rstrip() + f"\n[… cortado: {len(texto) - limite} caracteres omitidos]"


def extrair_zip_seguro(arquivo: Path, destino: Path) -> None:
    destino.mkdir(parents=True, exist_ok=True)
    raiz = destino.resolve()
    with zipfile.ZipFile(arquivo) as z:
        for membro in z.infolist():
            alvo = (destino / membro.filename).resolve()
            if not str(alvo).startswith(str(raiz)):
                continue  # ignora caminhos maliciosos (zip slip)
            if membro.is_dir():
                alvo.mkdir(parents=True, exist_ok=True)
            else:
                alvo.parent.mkdir(parents=True, exist_ok=True)
                with z.open(membro) as src, alvo.open("wb") as dst:
                    shutil.copyfileobj(src, dst)


def texto_mensagem(msg: dict) -> tuple[str, list[tuple[str, str, str]]]:
    """Retorna (texto, artefatos[(id, titulo, conteudo)]) de uma mensagem exportada."""
    partes, artefatos = [], []
    for bloco in msg.get("content") or []:
        tipo = bloco.get("type")
        if tipo == "text" and bloco.get("text"):
            partes.append(bloco["text"])
        elif tipo == "tool_use":
            entrada = bloco.get("input") or {}
            if isinstance(entrada, dict) and entrada.get("content"):
                artefatos.append((str(entrada.get("id") or entrada.get("title") or "artefato"),
                                  str(entrada.get("title") or entrada.get("id") or "Artefato"),
                                  str(entrada["content"])))
    texto = "\n".join(partes) if partes else (msg.get("text") or "")
    return texto, artefatos


def converter_conversa(conv: dict) -> tuple[str, dict] | None:
    msgs = conv.get("chat_messages") or []
    if len(msgs) < 2:
        return None
    titulo = conv.get("name") or "Conversa sem título"
    data = (conv.get("created_at") or "")[:10]
    linhas = []
    artefatos: dict[str, tuple[str, str]] = {}
    ultima_resposta = max((i for i, m in enumerate(msgs) if m.get("sender") == "assistant"), default=-1)
    for i, m in enumerate(msgs):
        texto, arts = texto_mensagem(m)
        for aid, atitulo, conteudo in arts:
            artefatos[aid] = (atitulo, conteudo)  # fica a última versão
        if m.get("sender") == "human":
            linhas.append(f"**Você:** {cortar(texto, LIM_HUMANO)}")
            for anexo in m.get("attachments") or []:
                nome = anexo.get("file_name") or "anexo"
                linhas.append(f"> 📎 {nome}: {cortar(anexo.get('extracted_content') or '', LIM_ANEXO)}")
        else:
            limite = LIM_ASSISTENTE_FINAL if i == ultima_resposta else LIM_ASSISTENTE_MEIO
            linhas.append(f"**Claude:** {cortar(texto, limite)}")
    corpo = "\n\n".join(l for l in linhas if l.strip())
    if len(corpo) < 300:
        return None
    if artefatos:
        corpo += "\n\n## Versão final dos artefatos\n"
        for atitulo, conteudo in artefatos.values():
            corpo += f"\n### {atitulo}\n\n{cortar(conteudo, LIM_ARTEFATO)}\n"
    projeto = conv.get("project", {}).get("name") if isinstance(conv.get("project"), dict) else ""
    meta = {"titulo": titulo, "data": data, "mensagens": len(msgs), "projeto": projeto or ""}
    fm = (f"---\ntipo: conversa-importada\norigem: claude.ai\ntitulo: \"{titulo.replace(chr(34), '')}\"\n"
          f"data: {data}\nprojeto_origem: \"{meta['projeto']}\"\nmensagens: {len(msgs)}\n---\n\n# {titulo}\n\n")
    return fm + corpo + "\n", meta


def estrutura_pptx(caminho: Path) -> str:
    from pptx import Presentation

    prs = Presentation(str(caminho))
    linhas = [f"---\ntipo: estrutura-apresentacao\norigem: \"{caminho.name}\"\nslides: {len(prs.slides)}\n---\n",
              f"# Estrutura · {caminho.stem}\n", "| # | Layout | Título | Bullets | Tem gráfico/tabela/imagem |",
              "|---|---|---|---|---|"]
    for n, slide in enumerate(prs.slides, 1):
        titulo = ""
        if slide.shapes.title is not None and slide.shapes.title.has_text_frame:
            titulo = slide.shapes.title.text_frame.text.strip().replace("\n", " ")[:80]
        bullets = 0
        extras = set()
        for sh in slide.shapes:
            if sh.has_text_frame and sh != slide.shapes.title:
                bullets += sum(1 for p in sh.text_frame.paragraphs if p.text.strip())
            if getattr(sh, "has_chart", False) and sh.has_chart:
                extras.add("gráfico")
            if getattr(sh, "has_table", False) and sh.has_table:
                extras.add("tabela")
            if sh.shape_type == 13:
                extras.add("imagem")
        linhas.append(f"| {n} | {slide.slide_layout.name} | {titulo.replace('|', '/')} | {bullets} | "
                      f"{', '.join(sorted(extras)) or '-'} |")
    return "\n".join(linhas) + "\n"


def main() -> None:
    utf8_stdio()
    ap = argparse.ArgumentParser()
    ap.add_argument("--origem")
    ap.add_argument("--vault")
    a = ap.parse_args()
    vault = achar_vault(a.vault)
    if not vault:
        sys.exit("Esta pasta não é um segundo cérebro.")
    origem = vault / (a.origem or "00-Inbox/importar")
    prep = origem / "_preparado"
    prep.mkdir(parents=True, exist_ok=True)
    manifesto_arq = prep / ".processados.json"
    manifesto = json.loads(manifesto_arq.read_text(encoding="utf-8")) if manifesto_arq.exists() else {}
    vistos = set(manifesto.values())

    # 1) descompactar
    for z in origem.glob("*.zip"):
        destino = origem / z.stem
        if not destino.exists():
            extrair_zip_seguro(z, destino)
            print(f"Descompactado: {z.name}")

    itens = []  # (id, tipo, titulo, data, tokens, caminho)
    contadores = {"C": 0, "P": 0, "D": 0, "A": 0}

    def registrar(prefixo: str, tipo: str, titulo: str, data: str, conteudo: str, destino: Path, chave: str) -> None:
        digest = hashlib.sha1(conteudo.encode("utf-8")).hexdigest()
        if digest in vistos:
            return  # já processado em rodada anterior, ou duplicado de outro arquivo
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(conteudo, encoding="utf-8")
        manifesto[chave] = digest
        vistos.add(digest)
        contadores[prefixo] += 1
        itens.append((f"{prefixo}{contadores[prefixo]:03d}", tipo, titulo, data, tokens(conteudo), rel(vault, destino)))

    ignoradas = 0
    for arq in sorted(origem.rglob("*")):
        if not arq.is_file() or "_preparado" in arq.parts or arq.suffix.lower() == ".zip":
            continue
        chave = rel(vault, arq)
        ext = arq.suffix.lower()
        try:
            if arq.name == "conversations.json":
                for conv in json.loads(arq.read_text(encoding="utf-8")):
                    r = converter_conversa(conv)
                    if not r:
                        ignoradas += 1
                        continue
                    conteudo, meta = r
                    nome = f"{meta['data']}-{slug(meta['titulo'], 50)}.md"
                    registrar("C", "conversa", meta["titulo"], meta["data"], conteudo,
                              prep / "conversas" / nome, f"{chave}#{conv.get('uuid', nome)}")
            elif arq.name == "projects.json":
                for proj in json.loads(arq.read_text(encoding="utf-8")):
                    nome = proj.get("name") or "Projeto"
                    partes = [f"---\ntipo: projeto-importado\norigem: claude.ai\ntitulo: \"{nome}\"\n---\n",
                              f"# {nome}\n", f"## Descrição\n{proj.get('description') or '-'}\n",
                              f"## Instruções do projeto\n{cortar(proj.get('prompt_template') or '-', 3000)}\n"]
                    for doc in proj.get("docs") or []:
                        partes.append(f"## Documento: {doc.get('filename', 'doc')}\n{cortar(doc.get('content') or '', 6000)}\n")
                    registrar("P", "projeto", nome, (proj.get("created_at") or "")[:10], "\n".join(partes),
                              prep / "projetos" / f"{slug(nome)}.md", f"{chave}#{proj.get('uuid', nome)}")
            elif arq.suffix.lower() == ".json":
                continue
            elif ext in TEXTO:
                conteudo = arq.read_text(encoding="utf-8", errors="replace")
                registrar("D", "texto", arq.stem, "", conteudo, prep / "documentos" / f"{slug(arq.stem)}.md", chave)
            elif ext in DOCS:
                from markitdown import MarkItDown

                conteudo = MarkItDown().convert(str(arq)).text_content
                conteudo = f"---\ntipo: documento-importado\norigem: \"{arq.name}\"\n---\n\n" + conteudo
                registrar("D", f"documento {ext}", arq.stem, "", conteudo,
                          prep / "documentos" / f"{slug(arq.stem)}.md", chave)
                if ext == ".pptx":
                    registrar("A", "estrutura de apresentação", arq.stem, "", estrutura_pptx(arq),
                              prep / "apresentacoes" / f"{slug(arq.stem)}-estrutura.md", chave + "#estrutura")
        except Exception as erro:  # noqa: BLE001 - relata e segue com os demais
            print(f"AVISO: não consegui processar {chave}: {erro}")

    manifesto_arq.write_text(json.dumps(manifesto, ensure_ascii=False, indent=1), encoding="utf-8")

    lista = prep / "lista.md"
    novas = ["| ID | Tipo | Título | Data | ~Tokens | Arquivo |", "|---|---|---|---|---|---|"]
    novas += [f"| {i} | {t} | {ti.replace('|', '/')[:70]} | {d} | {tk} | {c} |" for i, t, ti, d, tk, c in itens]
    cabecalho = ("# Materiais preparados nesta rodada\n\n"
                 "Escolha os IDs que valem a pena importar. Itens com muitos tokens custam mais para destilar.\n"
                 "(Itens de rodadas anteriores continuam em _preparado/, mas não aparecem nesta lista.)\n\n")
    lista.write_text(cabecalho + "\n".join(novas) + "\n", encoding="utf-8")

    total = sum(i[4] for i in itens)
    print(f"Preparados: {len(itens)} itens (~{total} tokens no total) · conversas triviais ignoradas: {ignoradas}")
    print(f"Lista para escolha: {rel(vault, lista)}")


if __name__ == "__main__":
    main()
