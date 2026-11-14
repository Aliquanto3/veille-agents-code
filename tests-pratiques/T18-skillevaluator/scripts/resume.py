import json, sys, collections, pathlib
root = pathlib.Path(sys.argv[1])
agg = collections.defaultdict(lambda: {"skills": [], "sev": "", "sugg": "", "val": set()})
for f in sorted(root.glob("*/skillevaluator-tier1.json")):
    d = json.loads(f.read_text(encoding="utf-8"))
    name = f.parent.name
    print(f"{name}: status={d['overall_status']} incomplets={d['incomplete_scans']} sev={d['severity_counts']}")
    for g in d["finding_groups"]:
        k = (g["check_name"], g["message"][:110])
        a = agg[k]; a["skills"].append(name); a["sev"] = g["severity"]; a["sugg"] = (g.get("suggestion") or "")[:120]
        a["val"].update(g.get("validators") or [])
print()
for (chk, msg), a in sorted(agg.items(), key=lambda kv: (-len(kv[1]["skills"]), kv[0])):
    print(f"[{a['sev']}] {chk} | {','.join(sorted(a['val']))} | n={len(a['skills'])} | {msg}")
    print(f"      skills: {', '.join(a['skills'][:6])}{'…' if len(a['skills'])>6 else ''}")
