---
name: cerebro-consolidar
description: Manutenção periódica da memória do Segundo Cérebro - mescla padrões duplicados, descarta candidatos antigos, revisa regras sem reforço, arquiva projetos encerrados, roda retros pendentes e regenera o índice. Use quando a pessoa pedir "consolidar/limpar/organizar a memória", "manutenção do segundo cérebro", ou numa tarefa agendada semanal.
---

# Consolidação da memória (sugestão: semanal)

`$S` = `scripts/` na raiz do plugin (dois níveis acima desta skill).

1. **Retros pendentes:** rode `projeto.py listar`. Para cada entrega `final` com `retro: pendente`, avise a pessoa e ofereça fazer a retro (skill `cerebro-retro`). Numa execução agendada sem pessoa presente, apenas liste-as no relatório.
2. **Inbox parado:** se houver ditados pendentes há mais de 7 dias, sugira organizar (skill `cerebro-ingest`).
3. **Padrões: agente `curador`** (fase *consolidação*), em `90-Meta/padroes-apresentacao.md`, `estilo-e-tom.md` e `licoes-aprendidas.md`:
   - mesclar regras duplicadas ou parecidas (somando contagens);
   - candidatos sem repetição há 60+ dias → remover;
   - regras sem reforço há 90+ dias → marcar `(revisar)`;
   - manter cada arquivo com no máximo ~60 linhas.
4. **Projetos encerrados:** projetos com `status: encerrado` no `_resumo.md` e retros feitas → mover a pasta para `40-Arquivo/` (peça confirmação à pessoa antes de mover).
5. Rode `gerar_indice.py`.
6. Relatório em até 6 linhas: o que foi mesclado, removido, arquivado e o que está pendente.

Para agendar: sugira a ferramenta de tarefas agendadas do Claude (ex.: toda segunda às 9h, com o prompt "consolidar a memória do segundo cérebro" nesta pasta).
