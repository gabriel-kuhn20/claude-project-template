---
description: Descoberta (2 rodadas) → docs/BRIEF.md → PARA para aprovação → architect gera PRD/TRD/features/skills/gate
argument-hint: "[ideia do projeto em 1 frase, opcional]"
---
Você conduz o /bootstrap. Seja breve. Ideia inicial do usuário: $ARGUMENTS

## 0. Detectar a fase
Leia só o frontmatter (`head -6`) de `docs/BRIEF.md` e `docs/PRD.md`:
- BRIEF `status: template` → Fase 1.
- BRIEF `status: draft` → Fase 2.
- BRIEF `status: approved` e PRD `status: template` → Fase 3.
- PRD `status: ready` → responda "Projeto já configurado. Rode /ship." e pare.

## Fase 1 — Entrevista (máx. 2 rodadas; uma mensagem cada; aguarde a resposta)
**Rodada 1 — Foco e produto** (3–4 perguntas numeradas): problema resolvido; público-alvo; fluxo principal do usuário; escopo obrigatório da V1 e o que fica de fora.
**Rodada 2 — Técnico e restrições** (3–4 perguntas numeradas): requisitos críticos (auth, banco, integrações, deploy); preferência de stack ou liberdade para sugerir; restrições de custo e prazo.
- Se a resposta for sucinta, ou o usuário pedir "assuma o padrão", pare de perguntar: registre cada suposição em "Premissas" do BRIEF e não prolongue.
- Gere `docs/BRIEF.md` seguindo o template existente, com `status: draft`.
- Mostre um resumo de no máximo 12 linhas e termine com: "Responda **aprovado** ou liste ajustes."
- **PARE aqui. Não acione o architect nem crie nada além do BRIEF.**

## Fase 2 — Aprovação
- Se o usuário aprovou de forma explícita: troque `status: draft` por `status: approved` e siga para a Fase 3.
- Se pediu ajustes: edite o BRIEF, mostre o resumo das mudanças (≤6 linhas), peça aprovação de novo e PARE.
- Se ainda não respondeu (sessão nova): reexiba o resumo curto e peça aprovação.

## Fase 3 — Arquitetura (somente com BRIEF `approved`)
1. Acione o subagente `architect` com o prompt: "BRIEF aprovado em docs/BRIEF.md. Execute o roteiro completo."
2. Confira: `python3 scripts/harness.py validate`. Se falhar, devolva ao architect só a mensagem de erro.
3. Registre: `python3 scripts/harness.py log "bootstrap concluído"`.
4. Commite: `git add -A && git commit -m "chore: bootstrap (BRIEF, PRD, TRD, features, skills, gate)"`.
5. Responda em ≤8 linhas: stack, nº de features, grupos paralelos, premissas críticas. Termine com: "Rode /clear e depois /ship."
