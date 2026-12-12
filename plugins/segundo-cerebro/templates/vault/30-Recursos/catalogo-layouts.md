---
tipo: referencia
---

# Catálogo de layouts e formato do outline

O `outline.md` de cada entrega é o roteiro da apresentação. O PowerPoint é gerado automaticamente a partir dele.

## Formato de um slide

```markdown
## S05 · Título-mensagem do slide {layout: bullets}
- Bullet de primeiro nível com **destaque em negrito**
  - Sub-bullet (2 espaços de recuo)
> nota: texto para as notas do apresentador
%% ajuste: comentário de ajuste (oculto no Obsidian) %%
```

- `S05`: código fixo do slide. Nunca renumere; slides novos recebem o próximo código livre.
- Se o layout for omitido, vale `bullets`.

## Layouts

| Layout | Quando usar | Conteúdo |
|---|---|---|
| `capa` | Abertura | Linhas de texto viram subtítulo |
| `secao` | Divisória entre partes | Título (+ texto opcional) |
| `bullets` | Lista de pontos (padrão) | Bullets `-` |
| `dois-colunas` | Antes × depois, prós × contras | `### Coluna` seguido de bullets, para cada coluna |
| `kpi` | 2 a 4 números de destaque | `- 12% \| Receita vs. meta` (valor \| rótulo) |
| `grafico` | Comparações e tendências | Tabela Markdown; opção `tipo=colunas\|barras\|linha\|pizza`. Texto solto vira nota de fonte |
| `tabela` | Dados que precisam ser lidos | Tabela Markdown (até 5 colunas) |
| `linha-do-tempo` | Cronograma, marcos | `- Jan/26 \| Kickoff` (quando \| o quê) |
| `encerramento` | Fechamento, próximos passos | Como `secao` |
| `titulo-apenas` | Slide livre | Só o título |

Atalhos aceitos: `grafico-barras` (= `grafico tipo=barras`), `grafico-linha`, `grafico-pizza`, `comparacao` (= barras horizontais), `kpi-destaque`.

## Exemplos

```markdown
## S02 · Receita superou a meta em 12% {layout: kpi}
- +12% | Receita vs. meta
- R$ 3,2 mi | Faturamento no trimestre
- 94% | Clientes renovados

## S03 · Sul puxou o crescimento {layout: grafico tipo=colunas}
| Região | 2025 | 2026 |
|---|---|---|
| Sul | 10 | 14 |
| Sudeste | 22 | 23 |
Fonte: ERP, dez/2026

## S04 · Implantação em três fases {layout: linha-do-tempo}
- Jan | Diagnóstico
- Mar | Piloto
- Jun | Rollout

## S05 · O que muda com o novo processo {layout: dois-colunas}
### Hoje
- Aprovação manual
### Proposto
- Aprovação automática até R$ 10 mil
```

## Visual (cores, fontes, logo)

Vem do modelo oficial e do `30-Recursos/modelos-apresentacao/tema.yaml`, e não do outline.
