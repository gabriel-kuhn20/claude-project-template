# CLAUDE.md — regras estáveis (< 100 linhas; sem estado do projeto aqui)

## Projeto
<!-- >>> BOOTSTRAP:PROJECT (preenchido pelo architect no /bootstrap) -->
- Nome: (definido no /bootstrap)
- Stack: (definida no /bootstrap)
- Estrutura: (definida no /bootstrap)
- Idioma: docs e commits em pt-BR; código e identificadores em inglês
<!-- <<< BOOTSTRAP:PROJECT -->

## Fluxo (comandos em `.claude/commands/`)
- `/bootstrap`: entrevista → `docs/BRIEF.md` → PARA e espera aprovação → architect gera PRD, TRD, features, skills e gate.
- `/ship`: ciclo completo por feature (ou `parallel_group`). `/next` só dev · `/qa` só qa · `/audit` só auditor.
- Uma fase por sessão: rode `/clear` ao terminar `/bootstrap` e entre ciclos de `/ship`.

## Estado fora do chat (fonte da verdade)
- `docs/BRIEF.md` (status: template|draft|approved), `docs/PRD.md`, `docs/TRD.md` (status: template|ready).
- `.harness/features.json`: lista de features. Schema em `_schema` do próprio arquivo.
- `.harness/progress.txt`: log curto e append-only (início, tentativas de correção, bloqueios, conclusões).
- Estado só muda via `python3 scripts/harness.py {next|show|set|log|validate}`; nunca edite `features.json` à mão.

## Agentes (`.claude/agents/`)
| Agente | Modelo | Papel | Escreve código? |
|---|---|---|---|
| architect | opus | PRD/TRD/features/skills/gate, só após BRIEF aprovado | não |
| router | haiku | resume logs grandes e indica skill/contexto mínimo | não |
| scout | haiku | enxame: mapeia repo e call sites antes do dev (até 3 em paralelo) | não |
| dev | sonnet | 1 feature por sessão + testes | sim (só `files_scope`) |
| qa | sonnet | valida critérios de aceite do PRD + E2E | não |
| auditor | opus | review e segurança lendo só `git diff --cached` | não |

## Advisor (Opus, de plantão)
- Sessão principal: Sonnet, esforço alto (`model`, `effortLevel` no settings). Advisor: Opus (`advisorModel`).
- Consulte só em 3 momentos: antes de um plano/abordagem não trivial; mesmo erro 2x; antes de declarar pronto.
- Silêncio em turnos de rotina. O advisor nunca escreve código: ele orienta, Sonnet aplica.
- scout, router, qa, auditor e architect não consultam o advisor.

## Gate determinístico (0 tokens)
- `./init.sh gate` roda lint → typecheck → test. Comandos reais ficam em `init.sh` (bloco `BOOTSTRAP:COMMANDS`).
- Hooks em `.claude/settings.json`: `SubagentStop` roda o gate quando o `dev` termina; `PreToolUse` protege `.env`, `.git/` e `features.json`.
- Nunca desligue, afrouxe ou pule lint/typecheck/test para "passar" no gate.

## Regras de custo
- Falhas vão ao dev como **lista objetiva** (`arquivo:linha — erro`), nunca o log inteiro nem o histórico.
- Máximo **2 rodadas de correção** por feature (`MAX_FIX=2`). Estourou: `blocked`, registrar em `progress.txt`, escalar ao usuário.
- Máximo 2 `dev` em paralelo (`MAX_PARALLEL=2`), só no mesmo `parallel_group`, `files_scope` disjuntos, em git worktrees.
- Leia só o que precisa: `grep` da seção da feature no PRD/TRD, não o documento inteiro.
- Skills da stack em `.claude/skills/`: carregue só a relevante à tarefa.

## Git
- `git push` está bloqueado nas permissões: publicar é decisão do usuário.
- Commits por feature: `feat(Fnn): título`. Dev prepara (`git add`), o `/ship` commita após aprovação.
- Este repositório não tem vínculo com o template original; confira com `git remote -v`.

## Segurança
- Nunca leia/edite `.env*` (exceto `.env.example`) nem registre segredos em docs, logs ou commits.
- Validar toda entrada externa; sem segredos em código; dependências novas só com justificativa no TRD.
