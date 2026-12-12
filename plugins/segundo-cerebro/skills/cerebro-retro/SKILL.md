---
name: cerebro-retro
description: Fecha uma entrega do Segundo Cérebro e faz a retro - compara a primeira versão com a final, pergunta o que foi pontual, e transforma ajustes recorrentes em padrões aprendidos (estilo, visual, estrutura) para os próximos trabalhos. Use quando a pessoa disser "terminei", "fechar a entrega", "a apresentação foi aprovada/apresentada", "fazer a retro", ou quando houver retro pendente.
---

# Fechar entrega e fazer a retro

`$S` = `scripts/` na raiz do plugin (dois níveis acima desta skill). O objetivo é que a próxima apresentação precise de **menos rodadas de ajuste**.

## 1. Fechar (0 tokens)

```
uv run --no-project --script "$S/projeto.py" finalizar-entrega [--entrega <caminho>]
uv run --no-project --script "$S/retro_dados.py" [--entrega <caminho>]
```

`retro_dados.md` traz: nº de rodadas, slides mais alterados e o diff v1 → final por slide.

## 2. Detectar aprendizados: agente `curador`

Peça ao **curador**, na fase de *detecção*, para ler `retro-dados.md`, `changelog.md`, `90-Meta/padroes-apresentacao.md` e `90-Meta/estilo-e-tom.md`, e devolver candidatos classificados:
- categoria: visual · estrutura · texto · conteúdo · processo
- situação: **novo** · **reforça** (regra existente) · **contradiz** (regra existente)
- evidência: slide(s) e mudança

## 3. Três perguntas à pessoa (uma mensagem; pode responder por ditado)

```
Antes de fechar, 3 perguntas rápidas:
1. Algum destes ajustes foi específico deste caso e NÃO deve virar regra?
   <lista numerada curta dos candidatos>
2. Como a apresentação foi recebida? Algo deu muito certo ou errado na reunião?
3. Tem algo que você quer que nunca se repita?
```

## 4. Gravar a memória: agente `curador`

Com as respostas, peça ao **curador**, na fase de *gravação*, para:
- **reforçar** regras (incrementar contagem `(N×, últ. AAAA-MM-DD)`);
- **novo** visto 1 vez → seção *Candidatos*; se já era candidato → promover a regra (2×);
- **contradiz** → reduzir a contagem; contradita 2 vezes → remover ou reescrever;
- descartar o que a pessoa disse ser pontual;
- registrar respostas das perguntas 2 e 3 em `90-Meta/licoes-aprendidas.md`;
- atualizar `_resumo.md` e `decisoes.md` do projeto com o que foi apresentado/decidido;
- registrar a linha de métrica em `90-Meta/metricas.md` (data, entrega, rodadas, slides);
- listar regras **objetivas** (limites numéricos, padrão de gráfico, fontes) como *propostas para o tema/script*, sem aplicá-las.

Limite: `padroes-apresentacao.md` com no máximo ~60 linhas. Se passar, o curador consolida.

## 5. Mostrar o resumo e pedir aprovação

```
Retro: <entrega>
<N> rodadas de ajuste · <M> alterações · slides mais mexidos: S03, S05

✔ Reforçadas:  ...
＋ Novas regras: ...
＋ Candidatos:  ...
✖ Descartado:  ... (você disse que foi pontual)
⚙ Proposta p/ tema: ...

Aprovar? (ou diga o que mudar)
```

Propostas para o tema: se aprovadas, edite `30-Recursos/modelos-apresentacao/tema.yaml` (ex.: `regras.max_bullets`) e remova a regra do Markdown, porque agora o script a aplica sem custo.

## 6. Concluir

`uv run --no-project --script "$S/projeto.py" marcar-retro [--entrega <caminho>]` e `gerar_indice.py`. Confirme em 1 linha.
