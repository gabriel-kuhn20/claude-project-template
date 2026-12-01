#!/usr/bin/env python3
"""Utilitário determinístico (0 tokens) do harness. Só biblioteca padrão.

  harness.py next [--max N]   -> MODE=single|parallel|resume|done|stuck|empty IDS=F01[,F02] [REASON=...]
  harness.py show ID          -> JSON (1 linha) da feature
  harness.py set ID STATUS    -> pending|in_progress|done|blocked
  harness.py log MSG...       -> acrescenta "AAAA-MM-DD HH:MM MSG" em .harness/progress.txt
  harness.py validate         -> confere schema, dependências, ciclos
"""
import datetime
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEATURES = os.path.join(ROOT, ".harness", "features.json")
PROGRESS = os.path.join(ROOT, ".harness", "progress.txt")
STATUSES = ("pending", "in_progress", "done", "blocked")


def load():
    with open(FEATURES, encoding="utf-8") as f:
        return json.load(f)


def save(data):
    tmp = FEATURES + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, FEATURES)


def die(msg, code=1):
    print(msg, file=sys.stderr)
    sys.exit(code)


def find(data, fid):
    for feat in data.get("features", []):
        if feat.get("id") == fid:
            return feat
    die(f"feature não encontrada: {fid}")


def overlap(a, b):
    """Conservador: escopo vazio ou prefixos de glob que se tocam contam como conflito."""
    if not a or not b:
        return True
    for x in a:
        for y in b:
            bx, by = x.split("*")[0], y.split("*")[0]
            if x == y or bx.startswith(by) or by.startswith(bx):
                return True
    return False


def cmd_next(args):
    mx = 2
    if "--max" in args:
        mx = int(args[args.index("--max") + 1])
    feats = load().get("features", [])
    if not feats:
        print("MODE=empty IDS=")
        return
    done = {f["id"] for f in feats if f["status"] == "done"}
    running = [f["id"] for f in feats if f["status"] == "in_progress"]
    if running:
        print("MODE=resume IDS=" + ",".join(running))
        return
    ready = [f for f in feats if f["status"] == "pending" and all(d in done for d in f.get("depends_on", []))]
    if not ready:
        waiting = [f["id"] for f in feats if f["status"] == "pending"]
        blocked = [f["id"] for f in feats if f["status"] == "blocked"]
        if not waiting and not blocked:
            print("MODE=done IDS=")
        else:
            print(f"MODE=stuck IDS= REASON=pendentes:{','.join(waiting) or '-'} bloqueadas:{','.join(blocked) or '-'}")
        return
    chosen = [ready[0]]
    group = ready[0].get("parallel_group")
    if group and mx > 1:
        for f in ready[1:]:
            if len(chosen) >= mx:
                break
            if f.get("parallel_group") == group and not any(
                overlap(f.get("files_scope", []), c.get("files_scope", [])) for c in chosen
            ):
                chosen.append(f)
    print(f"MODE={'parallel' if len(chosen) > 1 else 'single'} IDS=" + ",".join(c["id"] for c in chosen))


def cmd_show(args):
    print(json.dumps(find(load(), args[0]), ensure_ascii=False))


def cmd_set(args):
    fid, status = args[0], args[1]
    if status not in STATUSES:
        die(f"status inválido: {status} (use {'|'.join(STATUSES)})")
    data = load()
    find(data, fid)["status"] = status
    save(data)
    print(f"{fid} -> {status}")


def cmd_log(args):
    line = datetime.datetime.now().strftime("%Y-%m-%d %H:%M") + " " + " ".join(args)
    with open(PROGRESS, "a", encoding="utf-8") as f:
        f.write(line + "\n")
    print(line)


def cmd_validate(_):
    data = load()
    feats = data.get("features", [])
    errs, ids = [], [f.get("id") for f in feats]
    for i, f in enumerate(feats):
        fid = f.get("id", f"#{i}")
        for key in ("id", "title", "status", "depends_on", "parallel_group", "files_scope"):
            if key not in f:
                errs.append(f"{fid}: campo ausente '{key}'")
        if ids.count(f.get("id")) > 1:
            errs.append(f"{fid}: id duplicado")
        if f.get("status") not in STATUSES:
            errs.append(f"{fid}: status inválido '{f.get('status')}'")
        if not isinstance(f.get("files_scope", []), list) or not f.get("files_scope"):
            errs.append(f"{fid}: files_scope deve ser lista não vazia")
        for d in f.get("depends_on", []):
            if d not in ids:
                errs.append(f"{fid}: depends_on inexistente '{d}'")
    graph = {f.get("id"): f.get("depends_on", []) for f in feats}
    state = {}

    def visit(n):
        if state.get(n) == 1:
            return True
        if state.get(n) == 2:
            return False
        state[n] = 1
        for m in graph.get(n, []):
            if m in graph and visit(m):
                return True
        state[n] = 2
        return False

    if any(visit(n) for n in graph):
        errs.append("ciclo em depends_on")
    groups = {}
    for f in feats:
        if f.get("parallel_group"):
            groups.setdefault(f["parallel_group"], []).append(f)
    for g, members in groups.items():
        for i, a in enumerate(members):
            for b in members[i + 1:]:
                if overlap(a.get("files_scope", []), b.get("files_scope", [])):
                    errs.append(f"grupo '{g}': {a['id']} e {b['id']} têm files_scope sobrepostos")
    if errs:
        die("INVÁLIDO:\n- " + "\n- ".join(errs))
    print(f"OK {len(feats)} features")


COMMANDS = {"next": cmd_next, "show": cmd_show, "set": cmd_set, "log": cmd_log, "validate": cmd_validate}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        die(__doc__, 64)
    COMMANDS[sys.argv[1]](sys.argv[2:])
