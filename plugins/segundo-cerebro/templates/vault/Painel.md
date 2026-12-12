---
tipo: painel
---

# 📊 Painel

> Precisa do plugin **Dataview** ativado (Configurações → Plugins da comunidade).

## Projetos

```dataview
TABLE status, cliente, atualizado
FROM "10-Projetos"
WHERE file.name = "_resumo"
SORT atualizado DESC
```

## Entregas em andamento

```dataview
TABLE titulo AS "Entrega", projeto, publico AS "Público", status
FROM "10-Projetos"
WHERE tipo = "outline" AND status != "final"
SORT file.mtime DESC
```

## Retros pendentes

```dataview
LIST titulo
FROM "10-Projetos"
WHERE tipo = "outline" AND status = "final" AND retro = "pendente"
```

## Ações em aberto

```dataview
TASK
FROM "10-Projetos"
WHERE !completed
GROUP BY file.folder
```

## Aprendizado: rodadas de ajuste por entrega

Se o segundo cérebro está aprendendo, este número cai com o tempo. Veja [[metricas]].
