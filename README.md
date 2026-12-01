# Template de projeto com agentes (Claude Code)

Repositório-template agnóstico de stack. Usa só recursos nativos do Claude Code: `CLAUDE.md`, `.claude/{commands,agents,skills}`, `settings.json` e hooks. O estado vive em disco (`docs/`, `.harness/`), então cada sessão é curta e limpa.

## Requisitos
Claude Code, `git` ≥ 2.28, `bash`, `python3` (só para `scripts/harness.py` e os hooks; sem dependências externas).

## Criar um projeto novo (sem vínculo com o template)
```bash
git clone <url-do-template> ~/template-agentes        # uma vez só
~/template-agentes/scripts/new-project.sh ~/projetos/meu-app
cd ~/projetos/meu-app && claude
```
O script copia o `HEAD` do template **sem `.git`**, faz `git init` novo, 1 commit inicial e **não cria remote**. Para já apontar ao novo repositório: `new-project.sh <destino> <url-do-novo-remote>`.
Alternativa no GitHub: marque este repo como *Template repository* e use "Use this template" (cria repo novo, sem fork e sem histórico).
`git push` está em `deny` no `settings.json`: você publica manualmente (`git remote -v` para conferir antes).

## Fluxo
| Passo | Comando | O que acontece |
|---|---|---|
| 1 | `/bootstrap` | Entrevista de até 2 rodadas → `docs/BRIEF.md` → **para e espera aprovação** |
| 2 | responder `aprovado` | architect (Opus) gera stack, `PRD.md`, `TRD.md`, `features.json`, skills da stack e comandos do gate |
| 3 | `/clear` | Sessão nova |
| 4 | `/ship` | dev → gate (0 tokens) → qa + auditor em paralelo → correção (máx. 2) → commit |
| 5 | `/clear` e repita `/ship` | Uma feature (ou `parallel_group`) por ciclo |

Manuais: `/next` (só dev), `/qa` (só qa), `/audit` (só auditor).

## Estrutura
```
CLAUDE.md                 regras estáveis (< 100 linhas)
init.sh                   gate: setup|lint|typecheck|test|e2e|gate
.claude/commands/         bootstrap, ship, next, qa, audit
.claude/agents/           architect(opus) router(haiku) scout(haiku) dev(sonnet) qa(sonnet) auditor(opus)
.claude/skills/           skills da stack (geradas no /bootstrap)
.claude/hooks/            gate.sh (SubagentStop) · guard.py (PreToolUse)
.claude/settings.json     permissões, deny de push, hooks
.harness/features.json    fila de features (schema em `_schema`)
.harness/progress.txt     log append-only (tentativas e bloqueios)
docs/                     BRIEF, PRD, TRD (frontmatter `status`)
scripts/harness.py        next|show|set|log|validate (0 tokens)
scripts/new-project.sh    instancia um projeto sem o remote do template
```

## Decisões de custo
- Roteamento: Sonnet (esforço alto) lidera e implementa; Haiku faz o enxame barato (`scout` mapeia repo e call sites, `router` tria logs); Opus entra como architect, auditor e **advisor de plantão**.
- Advisor (`advisorModel: "opus"` no settings, recurso experimental do Claude Code): consultado só antes de um plano, no mesmo erro 2x e antes de declarar pronto. Equivale a `claude --model sonnet --advisor opus`. Para desligar: `/advisor off`. Requer API da Anthropic ou assinatura (não funciona via Bedrock/Vertex) e não funciona com `DISABLE_TELEMETRY`.
- Seleção de feature, status, log e validação do schema são scripts (`harness.py`), não tokens.
- O gate roda por hook/script e devolve só as últimas 40 linhas da falha.
- Correção recebe apenas a lista objetiva de falhas. `MAX_FIX=2` por feature; estourou → `blocked` + escalada.
- Paralelismo: no máximo 2 `dev`, mesmo `parallel_group`, `files_scope` disjuntos, em git worktrees. O `/ship` valida os escopos antes e aborta o merge em caso de conflito.

## Limites conhecidos (leia antes de confiar cegamente)
- Restrições "somente leitura" de `qa`/`auditor`/`router` e "sem código" do `architect` são impostas por prompt e por `tools`; o `Bash` não pode ser limitado por subagente. Os hooks reforçam por `agent_type`, que depende de a sua versão do Claude Code incluí-lo no payload (sem ele, o `gate.sh` vira no-op e o `/ship` roda o gate explicitamente).
- `isolation: "worktree"` exige uma versão do Claude Code que suporte o parâmetro; sem ele, rode `/ship` com um ID por vez.
- Ajuste `MAX_FIX` e `MAX_PARALLEL` no topo de `.claude/commands/ship.md` e a linha de regras em `CLAUDE.md` juntos.
- Validado: `harness.py`, `init.sh`, `gate.sh`, `guard.py` e `new-project.sh` são executáveis e testados. Os comandos slash e os agentes só rodam dentro do Claude Code: faça um teste fim a fim num projeto-piloto pequeno antes de usar em produção.
