#!/usr/bin/env bash
# Cria um projeto novo a partir deste template, sem histórico nem remote do template.
# Uso: scripts/new-project.sh <destino> [url-do-novo-remote]
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST_ARG="${1:?uso: scripts/new-project.sh <destino> [url-do-novo-remote]}"
REMOTE_URL="${2:-}"

if [ -d "$DEST_ARG" ] && [ -n "$(ls -A "$DEST_ARG" 2>/dev/null)" ]; then
  echo "erro: '$DEST_ARG' já existe e não está vazio" >&2; exit 1
fi
mkdir -p "$DEST_ARG"
DEST="$(cd "$DEST_ARG" && pwd)"
case "$DEST/" in "$SRC"/*) echo "erro: destino dentro do template" >&2; exit 1 ;; esac

if git -C "$SRC" rev-parse --git-dir >/dev/null 2>&1; then
  if [ -n "$(git -C "$SRC" status --porcelain)" ]; then
    echo "aviso: o template tem mudanças não commitadas; só o que está no HEAD será copiado" >&2
  fi
  git -C "$SRC" archive HEAD | tar -x -C "$DEST"
else
  tar -C "$SRC" --exclude=.git -cf - . | tar -x -C "$DEST"
fi

cd "$DEST"
NAME="$(basename "$DEST")"
rm -f scripts/new-project.sh
chmod +x init.sh scripts/harness.py .claude/hooks/gate.sh .claude/hooks/guard.py

cat > README.md <<EOF
# $NAME

Projeto criado a partir do template de agentes para Claude Code.

1. \`claude\` → \`/bootstrap\` (entrevista, BRIEF, aprovação, PRD/TRD/features/gate) → \`/clear\`
2. \`/ship\` a cada ciclo → \`/clear\`

Regras do fluxo: \`CLAUDE.md\`. Estado: \`.harness/\`.
EOF

git init -q -b main
git add -A
git commit -q -m "chore: init from template"
if [ -n "$REMOTE_URL" ]; then git remote add origin "$REMOTE_URL"; fi

echo "Projeto criado em: $DEST"
echo "Remotes: ${REMOTE_URL:-nenhum (sem vínculo com o template)}"
echo "Próximo passo: cd \"$DEST\" && claude   # depois /bootstrap"
