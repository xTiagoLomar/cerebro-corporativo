---
name: cerebro-apresentacao
description: Monta apresentações (PowerPoint) a partir do que já está no Segundo Cérebro - histórico do projeto, decisões, modelos oficiais e padrões aprendidos do usuário. Use quando a pessoa pedir para "montar/preparar/fazer uma apresentação", "status report", "deck", "slides", "proposta para a diretoria", ou quiser continuar uma apresentação em andamento.
---

# Montar uma apresentação

`$S` = `scripts/` na raiz do plugin (dois níveis acima desta skill). Formato do outline e layouts: `30-Recursos/catalogo-layouts.md` no vault.

## Regra de ouro

O **outline.md é a fonte da verdade**. O .pptx é gerado pelo script `gerar_pptx.py` (0 tokens). Você e os agentes só escrevem/editam o outline. Nunca monte o .pptx "à mão".

## Continuar uma apresentação existente

Se a pessoa quer continuar: rode `projeto.py listar`, identifique a entrega, rode `projeto.py ativar-entrega --entrega <caminho>`, leia só `outline.md` e o fim do `changelog.md`. Para pedidos de mudança, use a skill `cerebro-ajustes`.

## Nova apresentação: fluxo

1. **Briefing (3 perguntas no máximo, uma mensagem):** qual projeto, para quem (público) e qual a mensagem principal. Se a pessoa já disse, não pergunte de novo.
2. **Criar a entrega:**
   `uv run --no-project --script "$S/projeto.py" nova-entrega --projeto "<PRJ>" --titulo "<título>" --estrutura <estrutura> --publico <público>`
   A estrutura vem de `30-Recursos/estruturas-narrativas/` (escolha pelo tipo de trabalho; se nenhuma servir, deixe em branco).
3. **Reunir material: agente `bibliotecario`.** Peça os fatos-chave do projeto para essa apresentação: resumo, decisões recentes, números, reuniões desde a última entrega. Ele devolve uma lista curta com fontes.
4. **Storyline: agente `estrategista`.** Passe o briefing, os fatos do bibliotecario, a estrutura narrativa e os caminhos de `90-Meta/padroes-apresentacao.md` e `30-Recursos/catalogo-layouts.md`. Ele devolve a mensagem central e a sequência de slides (título-mensagem + layout + 1 linha de conteúdo), em até 1 página.
5. **Ponto de controle:** mostre o storyline à pessoa e peça aprovação ou ajustes. Ajustes no storyline são baratos; ajustes depois de tudo escrito custam mais. Pequenas mudanças de ordem ou título você mesmo aplica; mudanças de narrativa voltam ao estrategista.
6. **Conteúdo: agente `redator`.** Passe o storyline aprovado, os fatos, o caminho do outline e os caminhos de `90-Meta/estilo-e-tom.md` e `catalogo-layouts.md`. Ele escreve o `outline.md` completo, no formato do catálogo, com IDs S01, S02…
7. **Gerar o PPTX (0 tokens):**
   `uv run --no-project --script "$S/gerar_pptx.py" "<pasta-da-entrega>"`
   Se houver `AVISO`, corrija no outline (você mesmo, se for pontual) e gere de novo. Na primeira geração o script salva `outline-v1.md`, usado na retro.
8. **Entregar:** responda em 2–3 linhas: caminho do .pptx, nº de slides, e como pedir ajustes:

```
Pronto: <arquivo>.pptx (N slides).
Para ajustes: cite o slide (ex.: "no S05, ..."), escreva comentários %% ajuste: ... %% no outline pelo Obsidian,
ou dite "ajuste S05: ..." (fica na fila, sem custo). Depois é só pedir "aplicar os ajustes".
```

## Economia

- Não leia o .pptx nem renderize imagens de slides, a menos que a pessoa peça uma conferência visual. Nesse caso, confira só os slides alterados.
- Não reimprima o outline na conversa: ele está no arquivo e no Obsidian.
- Se a sessão estiver longa (muitas rodadas), sugira `/clear`: tudo o que importa está em `outline.md` e `changelog.md`.
