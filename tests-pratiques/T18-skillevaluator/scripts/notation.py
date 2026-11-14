import json, random, re, sys, pathlib, itertools, collections
rap, skills, out = map(pathlib.Path, sys.argv[1:4])
d = json.loads(rap.read_text(encoding="utf-8"))
F = d["results"][0]["findings"]
sc = {tuple(sorted((f["metadata"]["entry_a"], f["metadata"]["entry_b"]))): f["metadata"]["score"] for f in F}
cls = collections.Counter(f["metadata"]["classification"] for f in F)
names = sorted(p.name for p in skills.iterdir() if p.is_dir())
def desc(n):
    t = (skills / n / "SKILL.md").read_text(encoding="utf-8")
    m = re.search(r"^description:\s*(.+?)\s*$", t, re.M)
    return m.group(1).strip().strip('"').strip("'") if m else "(pas de description)"
allp = [tuple(sorted(p)) for p in itertools.combinations(names, 2)]
top = sorted(sc, key=sc.get, reverse=True)[:10]
rng = random.Random(18)
rest = [p for p in allp if p not in top]
alea = rng.sample(rest, 10)
items = [(p, "signalee") for p in top] + [(p, "hasard") for p in alea]
rng.shuffle(items)
L = ["# T18 : notation à l'aveugle des paires de skills", "",
     "Vingt paires, dans un ordre tiré au hasard : dix signalées par l'outil comme les plus proches, dix tirées au hasard. Pour chacune, réponds à une seule question : **ces deux skills se marchent-elles dessus** (le modèle ou toi pourriez hésiter entre les deux pour une même demande) ? Écris `oui` ou `non` après « Réponse : ». Ne lis pas `cle-notation.json` avant d'avoir fini.", ""]
key = []
for i, (p, src) in enumerate(items, 1):
    L += [f"## Paire {i}", "", f"- **{p[0]}** : {desc(p[0])}", f"- **{p[1]}** : {desc(p[1])}", "", "Réponse : ", ""]
    key.append({"paire": i, "a": p[0], "b": p[1], "origine": src, "score": sc.get(p)})
(out / "notation.md").write_text("\n".join(L), encoding="utf-8")
(out / "cle-notation.json").write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8")
vals = sorted(sc.values())
print("paires possibles", len(allp), "| au-dessus de 0,5 :", len(sc), "| classes :", dict(cls))
print("au-dessus de 0,75 :", sum(v >= 0.75 for v in vals), "| 0,80 :", sum(v >= 0.8 for v in vals), "| 0,85 :", sum(v >= 0.85 for v in vals), "| médiane", vals[len(vals)//2])
for p in top: print(f"{sc[p]:.3f} {p[0]} / {p[1]}")
print("hasard:", [(a, b, sc.get((a, b))) for a, b in alea])
