---
description: Só o auditor (uso manual): review e segurança do git diff da feature em andamento (ou do ID informado)
argument-hint: "[ID opcional]"
---
1. ID: `$ARGUMENTS`; se vazio, a primeira feature `in_progress` de `.harness/features.json` (use `harness.py show`; sem nenhuma, informe e pare).
2. Acione `auditor` com: ID, diretório `.` e "diff = `git diff --cached`".
3. Mostre o veredito e as falhas exatamente como vieram (≤10 linhas). Não corrija nada.
