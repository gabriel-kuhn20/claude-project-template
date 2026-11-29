---
description: Só o qa (uso manual): valida a feature em andamento (ou o ID informado) contra o PRD
argument-hint: "[ID opcional]"
---
1. ID: `$ARGUMENTS`; se vazio, a primeira feature `in_progress` de `.harness/features.json` (use `harness.py show`; sem nenhuma, informe e pare).
2. Acione `qa` com: ID, diretório `.` e "diff = `git diff --cached`".
3. Mostre o veredito e a lista de falhas exatamente como veio (≤10 linhas). Não corrija nada.
