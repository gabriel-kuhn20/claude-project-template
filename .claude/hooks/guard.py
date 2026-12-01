#!/usr/bin/env python3
"""Hook PreToolUse (Write|Edit|MultiEdit), 0 tokens. Exit 2 bloqueia e explica ao agente.

Regras:
- ninguém edita .env* (exceto .env.example) nem .git/
- dev/qa/auditor/router/scout não editam .harness/features.json (só o /ship, via scripts/harness.py)
- architect só escreve em docs/, .harness/, .claude/, init.sh, CLAUDE.md, README.md, .env.example, .gitignore
As regras por agente dependem de `agent_type` no payload; sem ele, só valem as duas primeiras.
"""
import json
import os
import re
import sys


def block(msg):
    print(msg, file=sys.stderr)
    sys.exit(2)


try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)

path = (data.get("tool_input") or {}).get("file_path") or ""
if not path:
    sys.exit(0)

agent = data.get("agent_type") or ""
root = os.path.realpath(data.get("cwd") or ".")
rel = os.path.relpath(os.path.realpath(path), root).replace(os.sep, "/")

if rel != ".env.example" and re.search(r"(^|/)\.env(\.|$)", rel):
    block("Bloqueado: arquivos .env* não podem ser editados por agentes.")
if rel.startswith(".git/") or "/.git/" in rel:
    block("Bloqueado: não edite .git/.")
if agent in ("dev", "qa", "auditor", "router", "scout") and rel == ".harness/features.json":
    block("Bloqueado: features.json é atualizado só pelo /ship (python3 scripts/harness.py set).")
if agent == "architect":
    allowed = ("docs/", ".harness/", ".claude/")
    exact = ("init.sh", "CLAUDE.md", "README.md", ".env.example", ".gitignore")
    if not (rel.startswith(allowed) or rel in exact):
        block(f"Bloqueado: architect não edita código de aplicação ({rel}). Crie uma feature para o dev.")
sys.exit(0)
