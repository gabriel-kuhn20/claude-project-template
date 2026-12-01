---
description: Pipeline automático de uma feature (ou parallel_group): dev → gate → qa+auditor em paralelo → correção (máx. 2) → fechamento
argument-hint: "[F01 | F02,F03 | vazio = próxima(s) pendente(s)]"
---
Você apenas ORQUESTRA: não implemente nem revise código você mesmo. Saídas curtas. Constantes: MAX_FIX=2, MAX_PARALLEL=2.
Contador de correções por feature = nº de linhas `<ID> fix` em `.harness/progress.txt` (sobrevive a crash e `/clear`).

## 1. Selecionar
- Argumento `$ARGUMENTS` com IDs: use-os (valide com `harness.py show`). Vazio: `python3 scripts/harness.py next --max 2`.
- `MODE=empty` → "Rode /bootstrap" e pare. `MODE=done` → "Tudo concluído" e pare. `MODE=stuck` → mostre `REASON` e pare.
- `MODE=resume` → retome os IDs `in_progress`; se `git diff --cached --quiet` indicar mudanças já preparadas, pule a etapa 2.
- Pré-requisito: `git status --porcelain -- . ':(exclude).harness'` vazio (exceto no resume). Se não, peça commit/stash e pare.
- Para cada ID: `harness.py set <ID> in_progress` e `harness.py log "<ID> start"`.

## 2. Implementar
- Enxame Haiku (exceto F01, que parte do zero): antes do dev, acione até 3 `scout` na MESMA mensagem, cada um com 1 pergunta objetiva sobre a feature (ex.: "mapeie os módulos de <files_scope>", "ache os call sites de <símbolo>", "quais testes existentes cobrem <área>"). Junte as respostas num bloco CONTEXTO de ≤30 linhas e repasse ao dev.
- `single`: acione `dev` com "Implemente a feature <ID>."
- `parallel` (máx. 2, mesmo `parallel_group`, escopos disjuntos): acione os dois `dev` na MESMA mensagem, cada um com `isolation: "worktree"`. Anote caminho e branch de cada worktree.

## 3. Gate determinístico (0 tokens)
`./init.sh gate` (em worktree: `cd <dir> && ./init.sh gate`). Se falhar e o log tiver >60 linhas, acione `router` para reduzir a ≤15 linhas. Vá à etapa 5 com a lista de falhas.

## 4. Validação em paralelo
Com o gate verde, acione `qa` e `auditor` na MESMA mensagem, ambos com: ID, diretório do código (`.` ou o worktree) e "diff = `git -C <dir> diff --cached`". Leia só a 1ª linha (`VERDICT: PASS|FAIL`) de cada. Se ambos PASS → etapa 6. Senão, junte somente as linhas de falha dos que reprovaram.

## 5. Loop de correção com trava de custo
- Se o contador do ID já é ≥ MAX_FIX: `harness.py set <ID> blocked`, `harness.py log "<ID> BLOCKED: <falhas em 1 linha>"`, pare essa feature e escale ao usuário com a lista de falhas. A outra feature do grupo segue.
- Se as falhas repetem as da rodada anterior (mesmo erro 2x), consulte o advisor antes: peça causa raiz e correção em ≤8 linhas e anexe como "DIAGNÓSTICO" à lista.
- Senão: `harness.py log "<ID> fix <n+1>/2: <falhas em 1 linha>"` e acione `dev` com APENAS "Corrija a feature <ID>. Falhas:" + a lista objetiva (+ DIAGNÓSTICO, se houver; sem histórico, sem logs). Volte à etapa 3.

## 6. Fechamento (por feature aprovada)
- Antes de fechar, consulte o advisor uma vez ("algo impede declarar <ID> pronto?"). Se ele apontar bug real, trate como falha da etapa 5.
- `single`: `harness.py set <ID> done`; `harness.py log "<ID> done: <resumo de 1 linha>"`; `git add -A && git commit -m "feat(<ID>): <título>"`.
- `parallel`, para cada worktree: `git -C <dir> add -A -- . ':(exclude).harness' && git -C <dir> commit -m "feat(<ID>): <título>"`; na raiz: `git merge --no-ff <branch> -m "merge <ID>"`.
  Conflito: `git merge --abort`, `harness.py set <ID> pending`, `harness.py log "<ID> conflito de merge: rode /ship de novo"`.
  Após os merges: `./init.sh gate` na raiz (se falhar, registre e escale). Depois `harness.py set <ID> done` + `log` de cada um e `git add .harness && git commit -m "chore(harness): estado"`.
- Remova worktrees e branches mesclados: `git worktree remove <dir>` e `git branch -d <branch>`.

## 7. Encerrar o ciclo
Não inicie outro ciclo. Responda em ≤6 linhas: IDs concluídos/bloqueados, próximo `MODE`/IDs de `harness.py next` e "Rode /clear e depois /ship".
