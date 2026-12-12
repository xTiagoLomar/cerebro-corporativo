# Plugin Segundo Cérebro (Claude Code + Obsidian)

Segundo cérebro corporativo: guarda o contexto dos projetos num vault do Obsidian, monta apresentações a partir do que já foi discutido e dos modelos oficiais, e aprende com cada entrega. O consumo de tokens é controlado por agentes com o modelo adequado a cada etapa.

## Componentes

| Tipo | Nome | Função |
|---|---|---|
| Skill | `cerebro` | Menu e orientação (/cerebro) |
| Skill | `cerebro-setup` | Onboarding e criação do vault |
| Skill | `cerebro-importar` | Importação guiada (claude.ai, arquivos, apresentações, modelos) |
| Skill | `cerebro-ingest` | Organiza Inbox e ditados |
| Skill | `cerebro-consulta` | Perguntas sobre o histórico |
| Skill | `cerebro-apresentacao` | Monta apresentações (outline → PPTX) |
| Skill | `cerebro-ajustes` | Ajustes pontuais e em lote |
| Skill | `cerebro-retro` | Fecha a entrega e aprende |
| Skill | `cerebro-consolidar` | Manutenção periódica da memória |
| Agente | `bibliotecario` (Haiku) | Busca e leitura em volume |
| Agente | `triador` (Haiku) | Destilação de material bruto |
| Agente | `redator` (Sonnet) | Outline, slides, resumos |
| Agente | `estrategista` (Opus) | Storyline e revisão crítica |
| Agente | `curador` (Sonnet) | Memória de aprendizado |
| Hook | `UserPromptSubmit` | "ditado:" / "ajuste S05:" salvos sem chamar o modelo |
| Hook | `SessionStart` | Status do vault ao abrir a sessão |

## Scripts (todos via `uv run --script`, 0 tokens)

| Script | Função |
|---|---|
| `setup_vault.py` | Cria o vault a partir de `templates/vault` |
| `projeto.py` | Projetos e entregas (criar, ativar, finalizar, retro, listar) |
| `gerar_indice.py` | Gera `90-Meta/_indice.md` |
| `gerar_pptx.py` | outline.md + modelo + tema.yaml → .pptx |
| `extrair_tema.py` | Modelo .pptx/.potx → tema.yaml |
| `importar_preparar.py` | Converte, enxuga e lista materiais para importação |
| `retro_dados.py` | Diff v1 → final e estatísticas para a retro |

## Requisitos

- Claude Code (app desktop, aba Code; terminal; ou IDE)
- [uv](https://docs.astral.sh/uv/) no PATH (os scripts instalam as próprias dependências)
- Obsidian (opcional, recomendado: plugins Dataview e Templater)

## Desenvolvimento

Para testar localmente sem instalar: `claude --plugin-dir ./plugins/segundo-cerebro`, a partir da raiz do repositório.
