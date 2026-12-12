---
name: cerebro-setup
description: Cria e configura um novo Segundo Cérebro (vault do Obsidian) com onboarding guiado. Use quando a pessoa pedir para "configurar meu segundo cérebro", "criar o vault", "instalar/começar o segundo cérebro", ou quando /cerebro for usado numa pasta que ainda não é um segundo cérebro.
---

# Configuração do Segundo Cérebro (onboarding ~5 min)

Conduza como uma conversa simples, uma etapa por vez. `$S` = pasta `scripts/` na raiz do plugin (dois níveis acima desta skill). Rode scripts com `uv run --no-project --script "$S/<script>.py"`.

## Etapa 1 · Boas-vindas e pré-requisitos

Diga em 2–3 linhas o que o segundo cérebro faz (guarda o que é discutido nos projetos e usa isso para montar os próximos trabalhos, cada vez mais do jeito da pessoa).

Verifique em silêncio:
- `uv --version` funciona? Se não: oriente instalar o uv (`winget install astral-sh.uv` no Windows) e reabrir o Claude Code.
- A pasta atual está vazia ou é a pasta desejada? Se tiver outros arquivos, pergunte se quer criar aqui mesmo ou numa subpasta (ex.: `Segundo Cerebro`).

## Etapa 2 · Três perguntas

1. Como você quer ser chamado(a)?
2. Qual a sua área ou função? (ex.: consultoria, engenharia, comercial)
3. Que tipos de trabalho você costuma produzir? (ex.: status report, proposta comercial, diagnóstico)

## Etapa 3 · Criar o vault

```
uv run --no-project --script "$S/setup_vault.py" --destino "<pasta>" --nome "<nome>" --area "<área>" --trabalhos "<lista separada por vírgula>"
uv run --no-project --script "$S/gerar_indice.py" --vault "<pasta>"
```

O script nunca sobrescreve arquivos existentes. Confirme em 1 linha.

## Etapa 4 · Abrir no Obsidian (texto pronto)

```
Agora abra o Obsidian:
 1. Clique em "Abrir pasta como cofre" (Open folder as vault) e escolha esta pasta.
 2. Abra a nota "00-Comece-Aqui": ela é o seu guia.
 3. (Opcional, recomendado) Em Configurações → Plugins da comunidade, clique em
    "Ativar" e instale "Dataview" e "Templater". Eles deixam os painéis funcionando.
Me avise quando terminar ou se quiser pular esta parte.
```

## Etapa 5 · Modelos oficiais de apresentação

Pergunte se a empresa tem um modelo de PowerPoint (.pptx/.potx). Se sim:
1. Peça para colocar o arquivo em `30-Recursos/modelos-apresentacao/`.
2. Rode `extrair_tema.py "<arquivo>"`, que gera o `tema.yaml` com cores, fontes e layouts.
3. Leia só as linhas de aviso do script. Se algum layout ficou sem correspondência, mostre a lista de layouts do modelo (está comentada no fim do `tema.yaml`) e pergunte qual usar, depois edite o `tema.yaml`.

## Etapa 6 · Materiais existentes

Pergunte: "Você já tem projetos, documentos ou conversas no Claude que quer aproveitar?" Se sim, siga a skill `cerebro-importar`. Sugira também trazer 2–3 apresentações antigas que mostram o seu estilo: elas ensinam suas preferências desde o primeiro dia.

## Etapa 7 · Encerramento (texto pronto)

```
Tudo pronto! 🧠
No dia a dia, é só abrir o Claude Code nesta pasta e dizer o que precisa.
Dica que economiza: comece uma mensagem com "ditado:" para guardar uma ideia sem gastar nada.
Se ficar em dúvida, digite /cerebro.
```
