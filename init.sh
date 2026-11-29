#!/usr/bin/env bash
# Gate determinístico (0 tokens). Uso: ./init.sh {setup|lint|typecheck|test|e2e|gate}
# Os comandos reais são preenchidos pelo architect no /bootstrap (bloco abaixo).
# Comando vazio = etapa ignorada (a stack não tem a etapa). Falhas imprimem só as últimas linhas.
set -uo pipefail
cd "$(dirname "$0")"

# >>> BOOTSTRAP:COMMANDS
CONFIGURED=0      # o architect muda para 1 ao definir os comandos reais
SETUP_CMD=""      # ex.: "npm ci" | "pip install -r requirements.txt"
LINT_CMD=""       # ex.: "npm run lint"
TYPECHECK_CMD=""  # ex.: "npx tsc --noEmit"
TEST_CMD=""       # ex.: "npm test --silent"
E2E_CMD=""        # ex.: "npx playwright test" (usado só pelo qa)
# <<< BOOTSTRAP:COMMANDS

TAIL_LINES=40

run() { # run <nome> <comando>
  local name="$1" cmd="$2" out rc
  if [ -z "$cmd" ]; then echo "[skip] $name"; return 0; fi
  out=$(bash -c "$cmd" 2>&1); rc=$?
  if [ $rc -ne 0 ]; then
    echo "[FAIL] $name (exit $rc) — últimas $TAIL_LINES linhas:" >&2
    printf '%s\n' "$out" | tail -n "$TAIL_LINES" >&2
    return $rc
  fi
  echo "[ok] $name"
}

case "${1:-gate}" in
  setup)     run setup "$SETUP_CMD" ;;
  lint)      run lint "$LINT_CMD" ;;
  typecheck) run typecheck "$TYPECHECK_CMD" ;;
  test)      run test "$TEST_CMD" ;;
  e2e)       run e2e "$E2E_CMD" ;;
  gate)
    if [ "$CONFIGURED" != "1" ]; then
      echo "[skip] gate: projeto não configurado (rode /bootstrap)"
      exit 0
    fi
    run lint "$LINT_CMD" && run typecheck "$TYPECHECK_CMD" && run test "$TEST_CMD"
    ;;
  *) echo "uso: ./init.sh {setup|lint|typecheck|test|e2e|gate}" >&2; exit 64 ;;
esac
exit $?
