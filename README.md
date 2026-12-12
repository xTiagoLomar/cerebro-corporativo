# 🧠 Cérebro Corporativo: plugin Segundo Cérebro para Claude Code + Obsidian

Um segundo cérebro para o trabalho corporativo:

- **Guarda o contexto dos projetos** (decisões, reuniões, números, entregas) num vault do Obsidian.
- **Monta apresentações em PowerPoint** a partir do que já foi discutido, no modelo oficial da empresa.
- **Aprende com cada entrega**: os ajustes que você repete viram preferências aplicadas automaticamente.
- **Economiza tokens**: cada etapa usa o modelo do Claude adequado (Haiku, Sonnet ou Opus). Ditados e ajustes começados com `ditado:` ou `ajuste S05:` são guardados sem custo, e o PowerPoint é gerado por script.

## Como instalar (5 minutos)

1. Instale o **Obsidian** ([obsidian.md](https://obsidian.md)), o **Claude** (app desktop com Claude Code) e o **uv**:
   ```powershell
   winget install astral-sh.uv
   ```
2. Abra o Claude Code no terminal (comando `claude`) e rode, uma linha por vez:
   ```
   /plugin marketplace add xTiagoLomar/cerebro-corporativo
   /plugin install segundo-cerebro@cerebro-corporativo
   ```
3. Crie uma pasta vazia para o seu segundo cérebro, abra o Claude Code nela (aba Code do app) e diga:
   **"quero configurar meu segundo cérebro"**. O resto é guiado.

Depois disso, é só abrir o Claude Code na pasta e conversar normalmente. Em caso de dúvida, digite `/cerebro`.

## Atualizar

```
/plugin marketplace update cerebro-corporativo
```

## Como funciona

| Peça | Função |
|---|---|
| **Obsidian** | Onde você lê e navega pelas notas, painéis e roteiros |
| **Claude Code** | Onde você pede as coisas, conversando |
| **Pasta do vault** | Onde tudo fica guardado, no seu computador |

Detalhes técnicos (skills, agentes, hooks e scripts): [plugins/segundo-cerebro/README.md](plugins/segundo-cerebro/README.md).

## Estrutura do repositório

```
.claude-plugin/marketplace.json     ← vitrine do marketplace
plugins/segundo-cerebro/
  .claude-plugin/plugin.json        ← manifesto do plugin
  skills/                           ← o "como fazer"
  agents/                           ← o "quem faz" (cada um com seu modelo)
  hooks/hooks.json                  ← ditado sem custo e status da sessão
  scripts/                          ← automações em Python (uv)
  templates/vault/                  ← vault inicial (guias, memória, modelos)
```

## Para quem mantém o plugin

Ao publicar uma nova versão, aumente `version` em `plugins/segundo-cerebro/.claude-plugin/plugin.json` e em `.claude-plugin/marketplace.json`.

## Licença

[MIT](LICENSE): livre para usar, modificar e distribuir, mantendo o aviso de copyright.
