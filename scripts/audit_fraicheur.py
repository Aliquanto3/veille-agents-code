"""Audite l'intégrité, la fraîcheur (>45j), les alertes sécurité/licences et la couverture de la veille.

Usage :
  uv run --no-project python -I scripts/audit_fraicheur.py [--jours 45] [--gel-jours 60] [--gh] [--json]

Mode hors ligne (défaut) :
  - vérifie la parité exacte entre synthese/bilan.json et synthese/donnees.json ;
  - valide le schéma 3 axes v0.3 de chaque outil ;
  - impose `type` (liste fermée, méthode §9) et `conformite.spdx` (expression SPDX dont chaque identifiant est
    dans la liste fermée de scripts/licences_spdx.py, ou LicenseRef-*, NOASSERTION, NONE) : une valeur absente
    ou invalide est une erreur structurelle ; avertit quand le texte de licence cite une licence restrictive
    alors que le SPDX ne contient que des licences permissives (badge trompeur) ;
  - recense les alertes sécurité/licences et les risques bloquants ou en vigilance ;
  - liste les outils actifs à rafraîchir (verifie_le > --jours) ;
  - impose une `alerte` sur tout risque `bloquant` et l'existence dans bilan.json des outils
    cités par synthese/capsules-plan.json (erreurs structurelles) ;
  - signale les licences refusées sans validation chez un grand compte (AGPL, BUSL, SSPL,
    Commons Clause, Rider, aucune, CC BY-NC, ELv2, non OSI) dont le risque n'est pas `bloquant`
    et qui n'ont pas de `conformite.derogation` écrite ;
  - mesure la couverture des liens dans sources/*.txt (`url` ou `urls_alias` de donnees.json)
    et liste les liens absents.

Mode en ligne (--gh) :
  - interroge `gh api repos/<p>/<d>` sur les dépôts GitHub actifs pour détecter
    les dépôts archivés, gelés (> --gel-jours depuis pushed_at), sans licence (spdx null),
    à licence non reconnue (NOASSERTION) ou dont la licence SPDX a changé.

Code de retour : 0 si parité et schéma valides, 1 en cas d'erreur structurelle.
"""

import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))  # python -I ne met pas le dossier du script dans sys.path
from generer_html import COLLEGUES_IMPLEMENTE, DEMOS_PAR_TEST, RISQUE_SANS_BADGE, dossiers_tests, trouver_dossier  # noqa: E402
from licences_spdx import MOTIF_TEXTE_RESTRICTIF, PERMISSIVE, analyser, erreur_spdx  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
MOTIF_URL = re.compile(r"https?://[^\s<>\"')\]]+")
MOTIF_GH = re.compile(r"https?://github\.com/([\w.-]+)/([\w.-]+)")

DECISIONS_PERSO = {"Déjà en place", "Intégrer", "S'inspirer", "À trancher", "Écarter", "Hors périmètre"}
DECISIONS_AXE = {"Adopter/Intégrer", "Tester", "S'inspirer", "Veille", "Écarter", "Hors périmètre"}
STATUTS = {"conclu", "ouvert"}
RISQUES = {"ok", "vigilance", "bloquant"}
# Licences qu'un grand compte refuse sans validation écrite (méthode §4 et §4.1).
MOTIF_LICENCE_RESTRICTIVE = re.compile(
    r"AGPL|BUSL|SSPL|Commons Clause|Rider|\baucune\b|CC BY-NC|ELv2|Elastic License|non.OSI", re.IGNORECASE
)
# Liste fermée des types (méthode §9) ; doit rester alignée sur TYPES de scripts/generer_html.py.
TYPES = {"outil", "plugin-skill", "serveur-mcp", "bibliotheque", "modele", "methode", "natif", "ressource"}


def canon(url: str) -> str:
    u = urlparse(url.strip().rstrip(".,;"))
    chemin = re.sub(r"\.git$", "", u.path.rstrip("/"))
    return f"{u.netloc.lower().removeprefix('www.')}{chemin}".lower()


def gh_repo(proprietaire: str, nom: str) -> dict | None:
    res = subprocess.run(["gh", "api", f"repos/{proprietaire}/{nom}"], capture_output=True, text=True, encoding="utf-8")
    if res.returncode != 0:
        return None
    try:
        return json.loads(res.stdout)
    except json.JSONDecodeError:
        return None


def est_actif(entree: dict) -> bool:
    axes = entree.get("axes") or {}
    return (
        entree.get("decision") in {"Déjà en place", "Intégrer", "À trancher"}
        or axes.get("clients_gc") in {"Adopter/Intégrer", "Tester"}
        or axes.get("collegues") in {"Adopter/Intégrer", "Tester"}
    )


def auditer_classements(racine: Path, aujourd_hui: date, seuil_jours: int, erreurs: list[str], avertissements: list[str]) -> None:
    """data/classements-publics.json (facultatif) : JSON valide, configurations classées complètes, collecte récente."""
    chemin = racine / "data" / "classements-publics.json"
    if not chemin.exists():
        return
    try:
        classements = json.loads(chemin.read_text(encoding="utf-8"))
        configs = classements["configurations"]
        collecte = date.fromisoformat(classements["collecte_le"])
    except (ValueError, KeyError, TypeError) as exc:
        erreurs.append(f"classements-publics.json invalide : {exc!r}")
        return
    age = (aujourd_hui - collecte).days
    if age < 0:
        erreurs.append(f"classements-publics.json : collecte_le {collecte} est dans le futur")
    elif age > seuil_jours:
        avertissements.append(f"classements-publics.json : collecte du {collecte} vieille de {age} jours (> {seuil_jours}), à refaire")
    for c in configs:
        tb = c.get("terminal_bench") or {}
        nom = f"{c.get('harnais')} + {c.get('modele')}"
        if tb.get("statut") == "classe":
            if not est_taux(tb.get("score")) or not tb.get("version"):
                erreurs.append(f"classements-publics.json : {nom} est « classe » sans score ou sans version")
            elif not ic95_valide(tb.get("ic95"), tb["score"]):
                erreurs.append(f"classements-publics.json : {nom} a un IC95 invalide (2 taux entre 0 et 1 qui encadrent le score)")
        pp = tb.get("plus_proche")
        if pp is not None and (not isinstance(pp, dict) or not est_taux(pp.get("score")) or not pp.get("version")):
            erreurs.append(f"classements-publics.json : {nom} a un « plus proche » sans score (taux entre 0 et 1) ou sans version")


def est_taux(x: object) -> bool:
    """Score de classement : taux entre 0 et 1 (0.658, pas 65.8)."""
    return isinstance(x, (int, float)) and not isinstance(x, bool) and 0 <= x <= 1


def ic95_valide(ic: object, score: float) -> bool:
    return isinstance(ic, list) and len(ic) == 2 and all(est_taux(v) for v in ic) and ic[0] <= score <= ic[1]


def auditer_demos(racine: Path, outils_bilan: dict, avertissements: list[str], demos_par_test: dict | None = None) -> None:
    """Avertit (jamais d'erreur) sur les démos du badge « Implémenté ».

    Fiche `demos/<id>/` sans outil au bilan, hors « Adopter/Intégrer » collègues ou à risque bloquant ;
    entrée de `DEMOS_PAR_TEST` sur un id absent, un test sans dossier ou un outil hors « Adopter/Intégrer ».
    """
    demos_par_test = DEMOS_PAR_TEST if demos_par_test is None else demos_par_test
    demos = racine / "demos"
    for dossier in sorted(d for d in demos.iterdir() if d.is_dir()) if demos.is_dir() else []:
        if dossier.name not in outils_bilan:
            avertissements.append(f"demos/{dossier.name}/ : aucun outil de ce nom dans bilan.json")
            continue
        entree = outils_bilan[dossier.name]
        collegues = (entree.get("axes") or {}).get("collegues")
        if collegues != COLLEGUES_IMPLEMENTE:
            avertissements.append(f"demos/{dossier.name}/ : axe collègues « {collegues} » au lieu de « Adopter/Intégrer » (pas de badge Implémenté)")
        if (entree.get("conformite") or {}).get("risque") == RISQUE_SANS_BADGE:
            avertissements.append(f"demos/{dossier.name}/ : risque de conformité bloquant (pas de badge Implémenté)")
    dossiers = dossiers_tests(racine)
    for outil_id, (test, _justification) in sorted(demos_par_test.items()):
        if outil_id not in outils_bilan:
            avertissements.append(f"DEMOS_PAR_TEST[{outil_id}] : aucun outil de ce nom dans bilan.json")
            continue
        if not trouver_dossier(test, dossiers):
            avertissements.append(f"DEMOS_PAR_TEST[{outil_id}] : aucun dossier tests-pratiques/ pour {test}")
        collegues = (outils_bilan[outil_id].get("axes") or {}).get("collegues")
        if collegues != COLLEGUES_IMPLEMENTE:
            avertissements.append(f"DEMOS_PAR_TEST[{outil_id}] : axe collègues « {collegues} » au lieu de « Adopter/Intégrer » (pas de badge Implémenté)")
        if (outils_bilan[outil_id].get("conformite") or {}).get("risque") == RISQUE_SANS_BADGE:
            avertissements.append(f"DEMOS_PAR_TEST[{outil_id}] : risque de conformité bloquant (pas de badge Implémenté)")


def auditer(seuil_jours: int, seuil_gel: int, verifier_gh: bool, racine: Path = RACINE, demos_par_test: dict | None = None) -> dict:
    donnees = json.loads((racine / "synthese" / "donnees.json").read_text(encoding="utf-8"))
    bilan = json.loads((racine / "synthese" / "bilan.json").read_text(encoding="utf-8"))

    outils_donnees = {o["id"]: o for o in donnees["outils"]}
    outils_bilan = bilan["outils"]
    problemes_valides = {p["id"] for p in donnees["problemes"]}

    erreurs: list[str] = []
    avertissements: list[str] = []

    # 1. Parité exacte et problèmes valides
    uniquement_donnees = sorted(set(outils_donnees) - set(outils_bilan))
    uniquement_bilan = sorted(set(outils_bilan) - set(outils_donnees))
    if uniquement_donnees:
        erreurs.append(f"Outils présents dans donnees.json mais absents de bilan.json : {uniquement_donnees}")
    if uniquement_bilan:
        erreurs.append(f"Outils présents dans bilan.json mais absents de donnees.json : {uniquement_bilan}")

    for oid, o in outils_donnees.items():
        pbs = o.get("problemes") or []
        if not pbs:
            erreurs.append(f"{oid} : aucun problème associé dans donnees.json")
        for pb in pbs:
            if pb not in problemes_valides:
                erreurs.append(f"{oid} : problème inconnu « {pb} » dans donnees.json")

    # 2. Validation schéma v0.3 + collecte alertes / fraîcheur
    aujourd_hui = date.today()
    date_defaut = bilan.get("date")
    alertes: list[dict] = []
    risques_non_ok: list[dict] = []
    a_rafraichir_actifs: list[dict] = []
    a_rafraichir_passifs: list[dict] = []
    stats_perso: Counter[str] = Counter()
    stats_gc: Counter[str] = Counter()
    stats_collegues: Counter[str] = Counter()
    stats_risque: Counter[str] = Counter()

    for oid, b in outils_bilan.items():
        dec = b.get("decision")
        if dec not in DECISIONS_PERSO:
            erreurs.append(f"{oid} : decision invalide « {dec} »")
        if b.get("statut") not in STATUTS:
            erreurs.append(f"{oid} : statut invalide « {b.get('statut')} »")
        for champ in ("preuve", "note"):
            if not isinstance(b.get(champ), str) or not b[champ].strip():
                erreurs.append(f"{oid} : champ requis manquant ou vide « {champ} »")

        verifie_le = b.get("verifie_le")
        if not verifie_le:
            erreurs.append(f"{oid} : champ requis « verifie_le » manquant")
        else:
            try:
                age = (aujourd_hui - date.fromisoformat(verifie_le)).days
                if age > seuil_jours:
                    item = {"id": oid, "verifie_le": verifie_le, "age_jours": age, "decision": dec, "clients_gc": (b.get("axes") or {}).get("clients_gc")}
                    if est_actif(b):
                        a_rafraichir_actifs.append(item)
                    else:
                        a_rafraichir_passifs.append(item)
            except ValueError:
                erreurs.append(f"{oid} : date verifie_le invalide « {verifie_le} »")

        axes = b.get("axes")
        if not isinstance(axes, dict):
            erreurs.append(f"{oid} : champ requis « axes » manquant")
        else:
            p_dec = axes.get("perso_projets")
            gc_dec = axes.get("clients_gc")
            col_dec = axes.get("collegues")
            if p_dec not in DECISIONS_PERSO:
                erreurs.append(f"{oid} : axes.perso_projets invalide « {p_dec} »")
            elif p_dec != dec:
                erreurs.append(f"{oid} : incohérence decision (« {dec} ») != axes.perso_projets (« {p_dec} »)")
            if gc_dec not in DECISIONS_AXE:
                erreurs.append(f"{oid} : axes.clients_gc invalide « {gc_dec} »")
            if col_dec not in DECISIONS_AXE:
                erreurs.append(f"{oid} : axes.collegues invalide « {col_dec} »")
            stats_perso[p_dec or "?"] += 1
            stats_gc[gc_dec or "?"] += 1
            stats_collegues[col_dec or "?"] += 1

        if b.get("type") is None:
            erreurs.append(f"{oid} : champ requis « type » manquant")
        elif b["type"] not in TYPES:
            erreurs.append(f"{oid} : type hors liste « {b['type']} » (attendu : {sorted(TYPES)})")

        if "projets_cibles" not in b or not isinstance(b["projets_cibles"], list):
            erreurs.append(f"{oid} : champ requis « projets_cibles » doit être une liste")

        conf = b.get("conformite")
        if not isinstance(conf, dict):
            erreurs.append(f"{oid} : champ requis « conformite » manquant")
        else:
            risque = conf.get("risque")
            if risque not in RISQUES:
                erreurs.append(f"{oid} : conformite.risque invalide « {risque} »")
            else:
                stats_risque[risque] += 1
            err_spdx = erreur_spdx(conf.get("spdx"))
            if err_spdx == "absent":
                erreurs.append(f"{oid} : champ requis « conformite.spdx » manquant")
            elif err_spdx:
                erreurs.append(f"{oid} : conformite.spdx {err_spdx}")
            else:
                terme = MOTIF_TEXTE_RESTRICTIF.search(conf.get("licence") or "")
                if terme and analyser(conf["spdx"])[0] == PERMISSIVE:
                    avertissements.append(
                        f"{oid} : le texte de licence cite « {terme.group(0)} » mais conformite.spdx "
                        f"« {conf['spdx']} » est permissif (ajouter la partie restrictive avec AND, méthode §9.3)"
                    )
            if not conf.get("licence") or not conf.get("note"):
                erreurs.append(f"{oid} : conformite.licence et conformite.note requis")
            if risque == "bloquant" and not b.get("alerte"):
                erreurs.append(f"{oid} : risque « bloquant » sans champ « alerte » (règle méthode §8)")
            licence_txt = conf.get("licence") or ""
            if (
                risque in RISQUES
                and risque != "bloquant"
                and MOTIF_LICENCE_RESTRICTIVE.search(licence_txt)
                and not (conf.get("derogation") or "").strip()
            ):
                avertissements.append(
                    f"{oid} : licence « {licence_txt} » refusée sans validation chez un grand compte, "
                    f"mais risque « {risque} » (passer en « bloquant » ou justifier dans conformite.derogation)"
                )
            if risque in ("bloquant", "vigilance"):
                risques_non_ok.append(
                    {
                        "id": oid,
                        "nom": outils_donnees.get(oid, {}).get("nom", oid),
                        "risque": risque,
                        "licence": conf.get("licence"),
                        "note": conf.get("note"),
                    }
                )

        if b.get("alerte"):
            alertes.append(
                {
                    "id": oid,
                    "nom": outils_donnees.get(oid, {}).get("nom", oid),
                    "risque": (conf or {}).get("risque", "?"),
                    "licence": (conf or {}).get("licence", "?"),
                    "alerte": b["alerte"],
                }
            )

    # 3. Couverture des listes sources/*.txt
    urls_sources: set[str] = set()
    for f in sorted((racine / "sources").glob("*.txt")):
        for u in MOTIF_URL.findall(f.read_text(encoding="utf-8", errors="replace")):
            urls_sources.add(canon(u.rstrip(".,;")))
    urls_donnees = {canon(o["url"]) for o in donnees["outils"] if o.get("url")}
    for o in donnees["outils"]:
        urls_donnees.update(canon(u) for u in o.get("urls_alias") or [])
    couvertes_donnees = len(urls_sources & urls_donnees)
    urls_non_couvertes = sorted(urls_sources - urls_donnees)

    # 3 bis. Capsules : chaque outil cité doit exister dans bilan.json
    plan_capsules = racine / "synthese" / "capsules-plan.json"
    if plan_capsules.exists():
        plan = json.loads(plan_capsules.read_text(encoding="utf-8"))
        for cap in plan.get("capsules", []):
            for oid in cap.get("outils", []):
                if oid not in outils_bilan:
                    erreurs.append(f"capsules-plan.json : {cap.get('id')} cite « {oid} », absent de bilan.json")

    # 4. Optionnel : contrôle GitHub en ligne sur les dépôts actifs
    controles_gh: list[dict] = []
    if verifier_gh:
        for oid, o in outils_donnees.items():
            b = outils_bilan.get(oid)
            if not b or not est_actif(b):
                continue
            m = MOTIF_GH.match(o.get("url") or "")
            if not m:
                continue
            prop, nom = m.group(1), re.sub(r"\.git$", "", m.group(2))
            info = gh_repo(prop, nom)
            if info is None:
                controles_gh.append({"id": oid, "depot": f"{prop}/{nom}", "statut": "erreur_api"})
                continue
            pushed = (info.get("pushed_at") or "")[:10]
            jours_push = (aujourd_hui - date.fromisoformat(pushed)).days if pushed else None
            spdx = (info.get("license") or {}).get("spdx_id")
            signaux: list[str] = []
            if info.get("archived"):
                signaux.append("archivé")
            if jours_push is not None and jours_push > seuil_gel:
                signaux.append(f"gelé ({jours_push}j sans push)")
            lic_connue = (b.get("conformite") or {}).get("licence", "")
            if spdx in (None, "NONE"):
                if not re.search(r"aucune|sans licence", lic_connue, re.IGNORECASE):
                    signaux.append(f"aucune licence détectée par GitHub vs « {lic_connue} » (tous droits réservés ?)")
            elif spdx == "NOASSERTION":
                signaux.append(f"licence non reconnue par GitHub (NOASSERTION) : lire le fichier LICENSE (connue : « {lic_connue} »)")
            elif spdx.lower() not in lic_connue.lower():
                signaux.append(f"licence SPDX « {spdx} » vs « {lic_connue} »")
            if signaux:
                controles_gh.append(
                    {
                        "id": oid,
                        "depot": info.get("full_name", f"{prop}/{nom}"),
                        "dernier_push": pushed,
                        "spdx": spdx,
                        "signaux": signaux,
                    }
                )

    auditer_classements(racine, aujourd_hui, seuil_jours, erreurs, avertissements)
    # La liste versionnée vise les tests de ce dépôt : sur une autre racine (fixtures), seulement si on la passe.
    auditer_demos(racine, outils_bilan, avertissements, demos_par_test if demos_par_test is not None else (DEMOS_PAR_TEST if racine == RACINE else {}))
    return {
        "date_audit": aujourd_hui.isoformat(),
        "date_bilan": date_defaut,
        "seuil_fraicheur_jours": seuil_jours,
        "total_outils": len(outils_bilan),
        "total_problemes": len(donnees["problemes"]),
        "erreurs": erreurs,
        "avertissements": avertissements,
        "stats": {
            "perso_projets": dict(stats_perso),
            "clients_gc": dict(stats_gc),
            "collegues": dict(stats_collegues),
            "risque": dict(stats_risque),
        },
        "couverture_sources": {
            "urls_uniques_sources": len(urls_sources),
            "presentes_dans_donnees_json": couvertes_donnees,
            "absentes_de_donnees_json": urls_non_couvertes,
        },
        "alertes_actives": alertes,
        "risques_bloquants": [r for r in risques_non_ok if r["risque"] == "bloquant"],
        "risques_vigilance": [r for r in risques_non_ok if r["risque"] == "vigilance"],
        "a_rafraichir_actifs": a_rafraichir_actifs,
        "a_rafraichir_passifs": a_rafraichir_passifs,
        "controles_gh": controles_gh,
    }


def afficher_markdown(rapport: dict) -> None:
    print(f"# Audit de fraîcheur et d'intégrité — {rapport['date_audit']}\n")
    print(f"- **Outils suivis** : {rapport['total_outils']} (sur {rapport['total_problemes']} problèmes)")
    print(f"- **Erreurs structurelles / parité** : {len(rapport['erreurs'])}")
    print(f"- **Avertissements de cohérence** : {len(rapport['avertissements'])}")
    print(f"- **Alertes sécurité / licences actives** : {len(rapport['alertes_actives'])}")
    print(f"- **Risques** : bloquant={rapport['stats']['risque'].get('bloquant', 0)}, vigilance={rapport['stats']['risque'].get('vigilance', 0)}, ok={rapport['stats']['risque'].get('ok', 0)}")
    print(f"- **Actifs à rafraîchir (>{rapport['seuil_fraicheur_jours']}j)** : {len(rapport['a_rafraichir_actifs'])}")
    cov = rapport["couverture_sources"]
    print(f"- **Couverture `sources/*.txt` dans `donnees.json`** : {cov['presentes_dans_donnees_json']} / {cov['urls_uniques_sources']} URLs uniques\n")

    if rapport["erreurs"]:
        print("## Erreurs structurelles (BLOQUANT)\n")
        for err in rapport["erreurs"]:
            print(f"- {err}")
        print()

    if rapport["avertissements"]:
        print("## Avertissements de cohérence (non bloquants)\n")
        for av in rapport["avertissements"]:
            print(f"- {av}")
        print()

    if cov["absentes_de_donnees_json"]:
        print("## Liens de `sources/*.txt` absents de `donnees.json` (ni `url` ni `urls_alias`)\n")
        for u in cov["absentes_de_donnees_json"]:
            print(f"- {u}")
        print()

    print("## Répartition 3 axes\n")
    for axe in ("perso_projets", "clients_gc", "collegues"):
        detail = ", ".join(f"{k}: {v}" for k, v in sorted(rapport["stats"][axe].items()))
        print(f"- **{axe}** : {detail}")
    print()

    if rapport["alertes_actives"]:
        print("## Alertes sécurité & licences actives\n")
        print("| Outil | Risque | Licence | Alerte |")
        print("|---|---|---|---|")
        for a in rapport["alertes_actives"]:
            print(f"| `{a['id']}` ({a['nom']}) | `{a['risque']}` | {a['licence']} | {a['alerte']} |")
        print()

    if rapport["a_rafraichir_actifs"]:
        print(f"## Outils actifs à rafraîchir (>{rapport['seuil_fraicheur_jours']} jours)\n")
        print("| Outil | Vérifié le | Âge (j) | Poste | Clients GC |")
        print("|---|---|---:|---|---|")
        for item in sorted(rapport["a_rafraichir_actifs"], key=lambda x: -x["age_jours"]):
            print(f"| `{item['id']}` | {item['verifie_le']} | {item['age_jours']} | {item['decision']} | {item['clients_gc']} |")
        print()

    if rapport["controles_gh"]:
        print("## Signaux GitHub (`--gh`)\n")
        for c in rapport["controles_gh"]:
            signaux = ", ".join(c.get("signaux", [c.get("statut", "?")]))
            print(f"- `{c['id']}` ({c['depot']}) : {signaux}")
        print()


def main() -> None:
    reconfigurer = getattr(sys.stdout, "reconfigure", None)
    if reconfigurer:
        reconfigurer(encoding="utf-8")

    analyseur = argparse.ArgumentParser(description="Audite parité, schéma 3 axes, alertes sécu/licences et fraîcheur de la veille.")
    analyseur.add_argument("--jours", type=int, default=45, help="Seuil de fraîcheur en jours (défaut : 45).")
    analyseur.add_argument("--gel-jours", type=int, default=60, help="Seuil de gel d'un dépôt GitHub en jours avec --gh (défaut : 60).")
    analyseur.add_argument("--gh", action="store_true", help="Contrôle en ligne via `gh api` des dépôts GitHub actifs.")
    analyseur.add_argument("--json", action="store_true", help="Sortie JSON structurée au lieu de Markdown.")
    args = analyseur.parse_args()

    rapport = auditer(args.jours, args.gel_jours, args.gh)
    if args.json:
        json.dump(rapport, sys.stdout, ensure_ascii=False, indent=1)
        print()
    else:
        afficher_markdown(rapport)

    if rapport["erreurs"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
