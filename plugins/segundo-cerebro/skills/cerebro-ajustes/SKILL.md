---
name: cerebro-ajustes
description: Aplica ajustes e melhorias pontuais numa apresentação do Segundo Cérebro, de forma econômica - por ID de slide (S05), por comentários %% ajuste %% no outline, ou pela fila de ajustes ditados. Use quando a pessoa pedir "aplicar os ajustes", "no slide 5 troque...", "muda o título do S03", "deixa mais curto", "troca por um gráfico", ou qualquer alteração numa apresentação já gerada.
---

# Aplicar ajustes numa apresentação

`$S` = `scripts/` na raiz do plugin (dois níveis acima desta skill).

## 1. Identifique a entrega

Use a entrega ativa (`.cerebro/estado.json` → `entrega_ativa`). Se não houver, rode `projeto.py listar` e pergunte.

## 2. Junte TODOS os pedidos pendentes (lote)

Fontes, nesta ordem:
1. Pedido feito na mensagem atual.
2. `ajustes-pendentes.md` da entrega (itens `- [ ]`) e `00-Inbox/ajustes-pendentes.md`.
3. Comentários no outline: rode `Grep` por `%% ?ajuste` no `outline.md`. A posição do comentário indica o slide.

Monte uma lista única: `S05 · encurtar título`, `S08 · trocar tabela por gráfico`...
Se um pedido não indicar o slide e não for óbvio, pergunte (uma vez, para todos os casos ambíguos).

## 3. Classifique e execute (modelo certo para cada tipo)

| Tipo | Exemplos | Quem faz |
|---|---|---|
| Pontual de texto | título, bullet, número, ortografia, cortar texto | **Você mesmo**, com Edit direto no bloco do slide (leia só o bloco: Grep por `## S05`) |
| Slide inteiro | reescrever slide, mudar layout, dividir/juntar slides, criar slide | Agente **redator**, com a lista de slides e pedidos (ele lê só esses blocos) |
| Narrativa | "a história não convence", reordenar, mudar a mensagem central | Agente **estrategista** propõe; mostre à pessoa antes de aplicar |

Regras de edição:
- Edite **só** os blocos citados. Nunca reescreva o arquivo inteiro.
- Slides novos recebem o próximo ID livre (ex.: S13), mesmo fora de ordem. Não renumere os existentes: os IDs precisam ser estáveis.
- Remova os comentários `%% ajuste %%` aplicados e marque `- [x]` na fila.

## 4. Gerar de novo (0 tokens)

`uv run --no-project --script "$S/gerar_pptx.py" "<pasta-da-entrega>"`
Se der erro de permissão, peça para fechar o arquivo no PowerPoint.

## 5. Registrar no changelog

Acrescente em `changelog.md` da entrega:

```
## Rodada N · AAAA-MM-DD
- S05: título encurtado
- S08: tabela → gráfico de barras
```

## 6. Responder em 1 linha

`✔ S05 e S08 atualizados · deck regerado (<arquivo>.pptx)`. Não reimprima conteúdo. Se houve AVISO do script, cite-o.

Se a sessão já tiver passado de umas 5 rodadas, sugira `/clear`: tudo está em `outline.md` e `changelog.md`.
