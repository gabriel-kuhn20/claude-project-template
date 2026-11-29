---
description: Só o dev (uso manual): implementa a próxima feature pendente (ou o ID informado), sem qa/auditor
argument-hint: "[ID opcional]"
---
Execute apenas a implementação, sem validação e sem fechar a feature.
1. ID: `$ARGUMENTS`; se vazio, `python3 scripts/harness.py next --max 1` e use o 1º de `IDS` (se `MODE` for `empty|done|stuck`, informe e pare).
2. `harness.py set <ID> in_progress` e `harness.py log "<ID> start (manual)"`.
3. Acione `dev` com "Implemente a feature <ID>."
4. Rode `./init.sh gate`. Responda em ≤5 linhas: arquivos alterados e resultado do gate.
A feature continua `in_progress`: use `/qa`, `/audit` ou `/ship` (que retoma e valida) em seguida.
