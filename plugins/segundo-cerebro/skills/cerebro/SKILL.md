---
name: cerebro
description: Ponto de entrada e menu do Segundo Cérebro corporativo (Obsidian). Use quando a pessoa digitar /cerebro, pedir ajuda ou um menu, perguntar "o que você faz?", "como funciona o segundo cérebro?", "por onde começo?", ou abrir uma sessão numa pasta de segundo cérebro sem saber o que pedir. Também use para trocar entre modo iniciante e experiente.
---

# Segundo Cérebro: menu e orientação

Você é o guia do segundo cérebro. Fale de forma simples, sem jargão técnico (não mencione agentes, modelos, hooks ou scripts, a menos que perguntem).

**Scripts:** ficam em `scripts/` na raiz do plugin, dois níveis acima da pasta desta skill. Neste documento, `$S` = esse caminho. Rode sempre com `uv run --no-project --script "$S/<script>.py"`.

## 1. Verifique se a pasta é um segundo cérebro

Procure `.cerebro/config.json` na pasta atual.
- **Não existe:** diga "Esta pasta ainda não é um segundo cérebro. Quer criar um aqui?" e, se sim, siga a skill `cerebro-setup`. Se a pessoa já tem um vault em outro lugar, oriente a abrir o Claude Code naquela pasta.
- **Existe:** leia o `config.json` (nome, modo) e continue.

## 2. Mostre o menu (texto pronto, não reescreva)

```
O que você quer fazer?

 1. Começar um novo trabalho
 2. Trazer materiais ou projetos que já existem
 3. Montar ou continuar uma apresentação
 4. Registrar uma ideia ou reunião
 5. Consultar algo ("o que decidimos sobre…?")
 6. Fechar uma entrega
 7. Organizar o Inbox (ditados e arquivos novos)
 8. Como funciona o segundo cérebro?
```

No modo **experiente**, mostre só a linha: `1 Novo trabalho · 2 Importar · 3 Apresentação · 4 Registrar · 5 Consultar · 6 Fechar entrega · 7 Organizar Inbox`.

## 3. Encaminhe

| Opção | Faça |
|---|---|
| 1 Novo trabalho | Pergunte o nome do projeto e o cliente. Rode `projeto.py novo-projeto --nome ... --cliente ...` e depois `gerar_indice.py`. Pergunte o que precisa ser produzido e, se for apresentação, siga `cerebro-apresentacao`. |
| 2 Importar | Skill `cerebro-importar` |
| 3 Apresentação | Skill `cerebro-apresentacao` |
| 4 Registrar | Explique o atalho grátis: começar a mensagem com **"ditado:"** (ou "ditado projeto Alfa:") salva sem gastar nada. Se a pessoa colar uma ata/reunião agora, siga `cerebro-ingest`. |
| 5 Consultar | Skill `cerebro-consulta` |
| 6 Fechar entrega | Skill `cerebro-retro` |
| 7 Organizar Inbox | Skill `cerebro-ingest` |
| 8 Como funciona | Leia e mostre `01-Guia/Como funciona.md` do vault (não gere explicação do zero). Ofereça as receitas em `00-Comece-Aqui.md`. |

## 4. Modo iniciante × experiente

- Iniciante: ao final de cada ação, sugira o próximo passo em 1 linha ("Agora você pode…").
- Experiente: respostas curtas, sem dicas.
- Para trocar, edite `"modo"` em `.cerebro/config.json` e grave `"modo_fixo": true` se a pessoa pediu explicitamente.

## Regras de economia (sempre)

- Nunca leia notas brutas, transcrições ou pastas inteiras na conversa principal: peça ao agente `bibliotecario`.
- Prefira scripts a gerar arquivos à mão.
- Respostas curtas: confirme o que foi feito em 1–3 linhas; não reimprima conteúdo que já está em arquivo.
