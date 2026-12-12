---
name: cerebro-consulta
description: Responde perguntas sobre o conteúdo do Segundo Cérebro - decisões, histórico, fatos, números, pendências e entregas de projetos e clientes. Use quando a pessoa perguntar "o que decidimos sobre...?", "qual o status do projeto...?", "quando foi...?", "quem é responsável por...?", "já fizemos algo parecido?", ou qualquer pergunta que dependa do histórico guardado no vault.
---

# Consultar o segundo cérebro

Busque em camadas e pare assim que tiver a resposta. Cada camada custa mais que a anterior.

| Camada | O quê | Quem lê |
|---|---|---|
| 0 | `90-Meta/_indice.md` | Você mesmo (é curto) |
| 1 | `_resumo.md` e `decisoes.md` do projeto identificado | Você mesmo |
| 2 | Reuniões, documentos, outlines, transcrições | Agente **bibliotecario** |

## Passos

1. Leia o índice e identifique projeto(s)/área(s) da pergunta. Se ambíguo, pergunte (lista curta).
2. Leia o resumo e/ou as decisões do projeto. Se responderem, responda.
3. Se não bastar, delegue ao **bibliotecario** com a pergunta exata e as pastas onde procurar. Ele devolve trechos curtos com o caminho de origem.
4. Responda de forma direta, citando a fonte como link do Obsidian: `[[decisoes]]`, `[[2026-11-12-reuniao-kickoff]]`.
5. Se a informação não existir no vault, diga isso claramente. Não complete com suposições.

## Perguntas abertas entre projetos

Para "já fizemos algo parecido?" ou "o que costuma dar errado em...?", delegue ao bibliotecario uma busca por palavras-chave em `10-Projetos/*/_resumo.md`, `90-Meta/licoes-aprendidas.md` e `40-Arquivo/`. Se o vault tiver `graphify-out/`, prefira consultá-lo (skill graphify), que evita varrer arquivos.
