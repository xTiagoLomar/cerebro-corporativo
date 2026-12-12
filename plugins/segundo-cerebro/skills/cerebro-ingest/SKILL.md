---
name: cerebro-ingest
description: Organiza o Inbox do Segundo Cérebro - processa ditados salvos com "ditado:", atas, anotações de reunião e arquivos novos, destilando-os em notas de projeto (decisões, ações, fatos). Use quando a pessoa pedir "organizar o Inbox", "processar meus ditados", "registrar esta reunião/ata", colar uma ata ou anotações longas, ou quando o aviso de início de sessão indicar itens pendentes.
---

# Organizar o Inbox

`$S` = `scripts/` na raiz do plugin (dois níveis acima desta skill).

## Princípio de economia

A conversa principal **não lê** o conteúdo bruto. Quem lê e destila é o agente **triador** (modelo barato), em lote. A conversa principal só recebe caminhos e resumos de 1 linha.

## Passos

1. **Liste o que há** (só nomes, sem abrir): `00-Inbox/ditados/*.md` com `status: pendente` e demais arquivos em `00-Inbox/` (exceto `importar/` e `ajustes-pendentes.md`).
   - Arquivos de `00-Inbox/importar/` → use a skill `cerebro-importar`.
   - Itens de ajuste → use a skill `cerebro-ajustes`.
2. **Se a pessoa colou uma ata ou texto longo na conversa:** salve o texto como está em `00-Inbox/<data>-<assunto>.md` (sem reescrever) e inclua no lote.
3. **Documentos não-Markdown** (PDF, DOCX, etc.) no Inbox: mova-os para `00-Inbox/importar/` e use `cerebro-importar`.
4. **Delegue ao triador** em lotes de até ~10 arquivos (em paralelo, se houver vários lotes). Passe a lista de caminhos e a lista de projetos existentes (de `90-Meta/_indice.md`). O triador:
   - destila cada item com o template `_templates/destilado.md`;
   - salva em `10-Projetos/<PRJ>/reunioes/<data>-<assunto>.md` (ou `20-Areas/` se não for de projeto);
   - acrescenta decisões novas em `10-Projetos/<PRJ>/decisoes.md`;
   - move o bruto para `40-Arquivo/transcricoes/` e marca `status: processado`;
   - devolve uma tabela curta: item → destino → 1 linha.
5. **Itens sem projeto claro:** o triador marca como `projeto: ?`. Pergunte à pessoa de uma vez só, com uma lista numerada.
6. **Atualize resumos:** para cada projeto que recebeu decisões ou reuniões novas, peça ao agente **redator** para atualizar o `_resumo.md` (máx. 1 página), lendo só o resumo atual e os destilados novos.
7. Rode `uv run --no-project --script "$S/gerar_indice.py"`.
8. Responda em até 5 linhas: quantos itens foram organizados, onde foram parar, e pendências (ex.: ações com prazo próximo).
