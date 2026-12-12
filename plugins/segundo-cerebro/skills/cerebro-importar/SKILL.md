---
name: cerebro-importar
description: Guia passo a passo para trazer para o Segundo Cérebro materiais e contextos que já existem fora dele - projetos e conversas do claude.ai (aba Chat), exportação de dados do Claude, documentos (PDF, Word, Excel, PowerPoint, e-mails), apresentações antigas e modelos oficiais. Use quando a pessoa disser "quero aproveitar um projeto do Claude", "tenho conversas/arquivos de um projeto", "importar", "trazer meus materiais", ou mencionar material existente ao começar um trabalho.
---

# Importação guiada

Linguagem simples, um passo por vez. `$S` = `scripts/` na raiz do plugin (dois níveis acima desta skill). Os textos prontos de cada guia estão em `references/guias.md`: **mostre o trecho correspondente, sem reescrever**.

## 1. Pergunte a origem

```
De onde vem o material que você quer trazer?

 a) De um Projeto no Claude (aba Chat)
 b) Arquivos no meu computador (PDF, Word, Excel, PowerPoint, e-mails)
 c) Apresentações antigas que mostram meu estilo
 d) Modelos oficiais de apresentação da empresa
 e) Todo o meu histórico do Claude (exportação de dados)
```

Mostre o guia da opção escolhida (seção correspondente de `references/guias.md`) e espere a pessoa avisar que terminou.

- **a)** O pacote de transferência é o caminho mais barato: o resumo é feito dentro do claude.ai, onde o contexto já está carregado. Se a pessoa colar o pacote direto na conversa, salve-o como está em `00-Inbox/importar/pacote-<projeto>.md` e pule para a etapa 4.
- **d)** Siga a etapa 5 da skill `cerebro-setup` (extrair_tema).

## 2. Prepare (0 tokens)

```
uv run --no-project --script "$S/importar_preparar.py"
```

O script converte, enxuga e deduplica tudo, e gera `00-Inbox/importar/_preparado/lista.md`. Na primeira execução ele instala dependências (pode levar 1–2 min); avise a pessoa.

## 3. A pessoa escolhe o que importar

Leia **somente** `lista.md` e mostre-a resumida (ID, título, data, ~tokens). Pergunte quais IDs importar. Sugira deixar de fora conversas pessoais ou triviais e avise quando um item for muito grande (> 20 mil tokens).

## 4. Destile (agente `triador`, modelo barato)

Delegue ao agente **triador** os itens escolhidos, em lotes de até ~8 itens por chamada (lotes independentes podem ir em paralelo). Para cada item, ele preenche o template de destilação e devolve só o caminho do arquivo gerado e 1 linha de resumo. Diga ao triador:
- a lista de arquivos de `_preparado/` a destilar;
- o projeto de destino, se a pessoa informou (senão, ele sugere um);
- que estruturas de apresentação (`apresentacoes/*-estrutura.md`) devem virar observações de estilo, não notas de projeto.

## 5. Consolide por projeto (agente `curador`)

Delegue ao **curador** a consolidação: criar o projeto se não existir (`projeto.py novo-projeto`), atualizar `_resumo.md` e `decisoes.md`, mover documentos para `10-Projetos/<PRJ>/documentos/`, e registrar preferências demonstradas como **Candidatos** em `90-Meta/padroes-apresentacao.md` (nunca como regra direta, a menos que apareçam em vários materiais). Originais vão para `40-Arquivo/importados/`.

## 6. Confirme e rode o índice

Rode `gerar_indice.py`. Mostre à pessoa um resumo curto, por exemplo:

```
Pronto! Criei o projeto "Cliente X" com:
 • 1 resumo do projeto
 • 7 decisões registradas
 • 4 documentos organizados
 • 2 preferências suas anotadas (vou confirmar quando se repetirem)
Quer começar um trabalho nesse projeto agora?
```

## Avisos importantes (diga quando fizer sentido)

- Não há sincronização automática com Projetos do claude.ai: para trazer novidades, repita o pacote de transferência.
- A exportação de dados traz **todas** as conversas, inclusive pessoais: a escolha da etapa 3 evita que entrem no vault.
- Sessões antigas do Claude Code (aba Code) ficam em `~/.claude/projects/`. Se a pessoa quiser, copie o `.jsonl` relevante para `00-Inbox/importar/` e trate como texto.
