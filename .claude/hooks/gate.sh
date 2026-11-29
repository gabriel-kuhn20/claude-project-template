#!/usr/bin/env bash
# Hook SubagentStop (0 tokens): ao terminar, o `dev` só sai se `./init.sh gate` passar.
# Exit 2 devolve o erro ao dev (1 correção grátis); stop_hook_active evita loop infinito.
# Só age quando o payload traz agent_type == "dev". Sem agent_type vira no-op e o /ship
# continua rodando o gate explicitamente.
in=$(cat)
IFS=$'\t' read -r active agent cwd < <(printf '%s' "$in" | python3 -c '
import sys, json
d = json.load(sys.stdin)
print("\t".join([str(d.get("stop_hook_active", False)).lower(), d.get("agent_type") or "-", d.get("cwd") or "."]))
' 2>/dev/null)

[ "${active:-false}" = "true" ] && exit 0
[ "${agent:--}" = "dev" ] || exit 0

cd "${cwd:-.}" 2>/dev/null || exit 0
[ -x ./init.sh ] || exit 0

out=$(./init.sh gate 2>&1); rc=$?
if [ $rc -ne 0 ]; then
  printf 'Gate falhou. Corrija antes de encerrar:\n%s\n' "$out" >&2
  exit 2
fi
exit 0
