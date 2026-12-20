"""Génère la page de lecture HTML autonome (v0.3 — 3 axes : Poste/Projets, Clients Grands Comptes, Collègues,
alertes sécurité/licences, synthèse visuelle, radar, matrice, verdicts par problème et rapport complet).

Usage : uv run --no-project --with markdown python -I scripts/generer_html.py <dossier_du_run> <sortie.html>

Entrées : synthese/donnees.json, synthese/bilan.json et <dossier_du_run>/research.md.
Sortie : un fichier HTML autonome.
"""

import html
import json
import math
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # python -I ne met pas le dossier du script dans sys.path
import historique_verdicts as hv  # noqa: E402
from licences_spdx import CLASSE_RANG, SPDX_SPECIAUX, ErreurSpdx, analyser  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
ANNEAUX = ["Adopter", "Essayer", "Évaluer", "Écarter"]
CLASSE_VERDICT = {
    "Adopter": "adopter",
    "Essayer": "essayer",
    "Évaluer": "evaluer",
    "Écarter": "ecarter",
    "Hors périmètre": "hors",
    "Non lu": "hors",
}
DECISIONS = {
    "Déjà en place": ("adopter", "en-place"),
    "Intégrer": ("adopter", "integrer"),
    "S'inspirer": ("essayer", "inspirer"),
    "À trancher": ("evaluer", "trancher"),
    "Écarter": ("ecarter", "ecarter"),
    "Hors périmètre": ("hors", "hors"),
}
DECISIONS_AXE = {
    "Adopter/Intégrer": "adopter",
    "Tester": "essayer",
    "S'inspirer": "essayer",
    "Veille": "evaluer",
    "Écarter": "ecarter",
    "Hors périmètre": "hors",
}
RISQUES = {
    "ok": ("adopter", "OK"),
    "vigilance": ("evaluer", "Vigilance"),
    "bloquant": ("ecarter", "Bloquant"),
}
# Badge « type » : liste fermée (docs/methode-veille-sota.md §9), validée par scripts/audit_fraicheur.py.
TYPES = {
    "outil": ("Outil", "Outil : CLI, application ou extension"),
    "plugin-skill": ("Plugin / skill", "Plugin, skill, agent ou commande pour un harnais d'agent de code"),
    "serveur-mcp": ("Serveur MCP", "Serveur MCP (Model Context Protocol)"),
    "bibliotheque": ("Bibliothèque", "Bibliothèque ou framework à intégrer dans du code"),
    "modele": ("Modèle", "Modèle de langage ou d'embedding (poids)"),
    "methode": ("Méthode", "Méthode, pratique ou workflow"),
    "natif": ("Natif", "Fonction native d'un harnais (par exemple Claude Code)"),
    "ressource": ("Ressource", "Liste, guide, cours, article, papier ou benchmark"),
}
# Barre d'inclusion : source unique du texte de l'encart de la page (la version détaillée est dans
# docs/methode-veille-sota.md §9). Chaque entrée : (texte court, précision en infobulle).
BARRE_INCLUSION = {
    "titre": "Barre d'inclusion : pourquoi un outil figure ici",
    "entree": [
        ("Lien reçu dans une vague de veille-liens", "Vague d'analyse d'une liste de liens reçus"),
        ("Thème top-down permanent (8 thèmes)", "Radar proactif des briques critiques d'entreprise, méthode §6"),
        ("Balayage mensuel de couverture", "scripts/balayer_couverture.py : topics à 200 étoiles minimum, mots-clés à 50"),
        ("Source publique lisible", "Dépôt ou page lisible sans compte ni accès privé"),
    ],
    "sortie": [
        ("« Écarter » sur les 3 axes : gardé avec sa raison", "Trace conservée pour ne pas réexaminer deux fois"),
        ("« Hors périmètre » : gardé pour la trace", "Hors agents de code, RAG, SLM et DevSecOps IA"),
        ("Risque « bloquant » : alerte en bandeau", "conformite.risque = bloquant, avec le champ alerte"),
        ("Non revérifié depuis plus de 45 jours : à rafraîchir", "Seuil de fraîcheur de la revue mensuelle"),
        ("Dépôt gelé depuis plus de 60 jours : vigilance", "Aucun push depuis plus de 60 jours (audit --gh)"),
    ],
}
ORIGINE = {
    "liste": "liste veille",
    "liste-doc": "article / papier",
    "nouveau": "ajout veille",
    "natif": "natif Anthropic",
    "balayage": "balayage",
}
COURT = {
    "methode": "Méthode",
    "contexte": "Contexte",
    "rag-donnees": "RAG & Données",
    "front": "Front",
    "tests": "Tests",
    "revue": "Revue",
    "chaine": "Chaîne d'outils",
    "gouvernance": "Gouvernance",
    "eval-redteam": "Évals & Red team",
    "couts": "Coûts",
    "routage": "Routage",
    "slm-modeles": "SLM & Modèles",
    "orchestration": "Orchestration",
    "observabilite": "Mesure",
    "experience": "Expérience",
    "veille": "Veille",
}
# Angles (degrés, sens trigonométrique, 0 = droite) : un quadrant par famille de problèmes.
ANGLES = {"concevoir": (90, 180), "verifier": (0, 90), "couts": (180, 270), "piloter": (270, 360)}
SEUIL_FRAICHEUR_JOURS = 45


def e(texte: str) -> str:
    return html.escape(texte, quote=True)


def badge(verdict: str) -> str:
    return f'<span class="badge {CLASSE_VERDICT.get(verdict, "hors")}">{e(verdict)}</span>'


def badge_axe(valeur: str | None) -> str:
    if not valeur:
        return '<span class="badge hors">—</span>'
    return f'<span class="badge {DECISIONS_AXE.get(valeur, "hors")}">{e(valeur)}</span>'


def badge_risque(conformite: dict | None) -> str:
    if not conformite:
        return '<span class="badge hors">—</span>'
    r = conformite.get("risque", "ok")
    cls, lib = RISQUES.get(r, ("hors", r))
    lic = conformite.get("licence", "")
    lic_html = f'<div class="petit">{e(lic)}</div>' if lic else ""
    return f'<span class="badge {cls}">{e(lib)}</span>{lic_html}'


def badge_type(entree: dict) -> str:
    """Badge du type d'entrée (liste fermée TYPES) ; tiret si absent ou inconnu."""
    cle = entree.get("type")
    if cle not in TYPES:
        return '<span class="badge hors" title="Type non renseigné">—</span>'
    libelle, aide = TYPES[cle]
    return f'<span class="badge type" title="{e(aide)}">{e(libelle)}</span>'


def badge_spdx(entree: dict) -> str:
    """Badge de licence SPDX, coloré selon la partie la plus restrictive de l'expression.

    Une expression à plusieurs licences affiche la licence décisive suivie de « + » ; l'expression complète et
    le texte libre restent dans l'infobulle. Une expression invalide ne s'affiche jamais comme permissive.
    """
    conf = entree.get("conformite") or {}
    spdx = conf.get("spdx")
    if not spdx:
        return '<span class="badge hors" title="Licence SPDX non renseignée">—</span>'
    try:
        rang, decisif, idents = analyser(spdx)
    except ErreurSpdx:
        return f'<span class="badge spdx inconnue" title="Expression SPDX invalide : {e(spdx)}">?</span>'
    classe, qualif = CLASSE_RANG[rang]
    libelle = decisif + (" +" if len(idents) > 1 else "")
    aide = SPDX_SPECIAUX.get(spdx, f"Licence SPDX : {spdx}") + f" ; partie la plus restrictive : {qualif}"
    if conf.get("licence"):
        aide += f" (texte relevé : {conf['licence']})"
    return f'<span class="badge spdx {classe}" title="{e(aide)}">{e(libelle)}</span>'


def badge_conformite(entree: dict) -> str:
    """Badge du risque de conformité (ok, vigilance, bloquant), sans le texte de licence."""
    r = (entree.get("conformite") or {}).get("risque")
    if r not in RISQUES:
        return '<span class="badge hors" title="Risque non renseigné">—</span>'
    cls, lib = RISQUES[r]
    return f'<span class="badge {cls}" title="Risque de conformité : {e(r)} (checklist 5 niveaux)">{e(lib)}</span>'


# Badge « Implémenté » par test : liste d'autorisation versionnée, jamais déduite de `preuve`.
# Revue du 2026-12-20 : sur 16 outils dont la preuve cite un test, 3 seulement ont un test qui montre l'outil fonctionner.
# id -> (test, justification). Une fiche `demos/<id>/` donne le badge sans figurer ici.
DEMOS_PAR_TEST = {
    "frontend-design": ("T7", "gardé à la note en aveugle (4,17 contre 4,00)"),
    "diff-cover": ("T4", "porte rapide ramenée de 4 à 22 s"),
    "compaction-brief": ("T16", "format de brief validé, 4 reprises sans perte"),
}
COLLEGUES_IMPLEMENTE = "Adopter/Intégrer"
RISQUE_SANS_BADGE = "bloquant"
SUFFIXES_TEST = {"bis": "bis", "ter": "ter", "élargi": "-elargi", "elargi": "-elargi"}
IDENT_TEST = re.compile(r"\bT(\d+)(?:\s?(bis|ter|élargi|elargi)\b)?")


def idents_tests(preuve: str) -> list[str]:
    """Identifiants de test cités : « T7, T12 » -> T7, T12 ; « T13 bis » -> T13bis ; « T8 élargi » -> T8-elargi."""
    return [f"T{n}{SUFFIXES_TEST.get(suffixe, '')}" for n, suffixe in IDENT_TEST.findall(unicodedata.normalize("NFC", preuve or ""))]


def fiches_demos(racine: Path = RACINE) -> set[str]:
    """Identifiants d'outil qui ont une fiche `demos/<id>/README.md`."""
    demos = racine / "demos"
    return {d.name for d in demos.iterdir() if (d / "README.md").is_file()} if demos.is_dir() else set()


def dossiers_tests(racine: Path = RACINE) -> list[str]:
    tp = racine / "tests-pratiques"
    return sorted(d.name for d in tp.iterdir() if d.is_dir()) if tp.is_dir() else []


def demo_implemente(outil_id: str, entree: dict, dossiers: list[str], demos: set[str]) -> tuple[str, str] | None:
    """(lien relatif depuis synthese/, origine) de la démo d'un outil collègues « Adopter/Intégrer », sinon None.

    Jamais de badge si `conformite.risque` vaut « bloquant ». La fiche `demos/<id>/README.md` est prioritaire ;
    à défaut, le test de `DEMOS_PAR_TEST` si son dossier existe.
    """
    if (entree.get("axes") or {}).get("collegues") != COLLEGUES_IMPLEMENTE:
        return None
    if (entree.get("conformite") or {}).get("risque") == RISQUE_SANS_BADGE:
        return None
    if outil_id in demos:
        return f"../demos/{outil_id}/README.md", f"fiche de démonstration demos/{outil_id}/README.md"
    if outil_id in DEMOS_PAR_TEST:
        test, justification = DEMOS_PAR_TEST[outil_id]
        dossier = trouver_dossier(test, dossiers)
        if dossier:
            return f"../tests-pratiques/{dossier}/", f"test pratique tests-pratiques/{dossier}/ ({justification})"
    return None


def badge_implemente(demo: tuple[str, str] | None) -> str:
    if not demo:
        return ""
    lien, origine = demo
    return f'<div class="badges"><a class="badge implemente" href="{e(lien)}" title="Implémenté : {e(origine)}">Implémenté</a></div>'


def cellule_badges(entree: dict) -> str:
    """Les trois badges d'une ligne, dans l'ordre type, licence SPDX, risque."""
    return f'<div class="badges">{badge_type(entree)} {badge_spdx(entree)} {badge_conformite(entree)}</div>'


def etiquettes_filtre(entree: dict) -> list[str]:
    """Étiquettes de filtre `type-…` et `risque-…` d'une entrée."""
    return [f"type-{entree.get('type', 'inconnu')}", f"risque-{(entree.get('conformite') or {}).get('risque', 'inconnu')}"]


def boutons_type_risque() -> str:
    """Boutons de filtre par type et par risque, à joindre au groupe de filtres d'un tableau."""
    types = "".join(f'<button data-filtre="type-{k}" title="{e(a)}">Type : {e(l)}</button>' for k, (l, a) in TYPES.items())
    risques = "".join(f'<button data-filtre="risque-{k}">Risque : {e(l)}</button>' for k, (_, l) in RISQUES.items())
    return types + risques


def barre_inclusion() -> str:
    """Encart de tête de page, généré depuis BARRE_INCLUSION."""

    def liste(titre: str, items: list[tuple[str, str]]) -> str:
        lis = "".join(f'<li title="{e(aide)}">{e(texte)}</li>' for texte, aide in items)
        return f"<div><h4>{e(titre)}</h4><ul>{lis}</ul></div>"

    b = BARRE_INCLUSION
    entree = liste("Critères d'entrée", b["entree"])
    sortie = liste("Sortie et signalement", b["sortie"])
    return (
        f'<aside class="barre-inclusion" id="inclusion" aria-label="{e(b["titre"])}">'
        f'<h2>{e(b["titre"])}</h2><div class="deux">'
        f'{entree}{sortie}'
        f'</div><p class="petit">Chaque ligne du bilan porte trois badges : type, licence SPDX, risque de conformité. '
        f'Méthode détaillée : docs/methode-veille-sota.md §9.</p></aside>'
    )


def lien_outil(outil: dict) -> str:
    if not outil.get("url"):
        return e(outil["nom"])
    return f'<a href="{e(outil["url"])}" target="_blank" rel="noopener">{e(outil["nom"])}</a>'


def badge_decision(outil: dict) -> str:
    b = outil["bilan"]
    statut = "" if b["statut"] == "conclu" else ' <span class="statut-ouvert">à confirmer</span>'
    return f'<span class="badge {DECISIONS[b["decision"]][0]}">{e(b["decision"])}</span>{statut}'


def anneau_final(bilan: dict) -> str:
    """Anneau du radar après les tests : on adopte ce qu'on intègre, on écarte ce qu'on n'installe pas."""
    decision = bilan["decision"]
    if decision in ("Déjà en place", "Intégrer"):
        return "Adopter" if bilan["statut"] == "conclu" else "Essayer"
    return {"À trancher": "Évaluer", "Hors périmètre": "Hors périmètre"}.get(decision, "Écarter")


def etiquette_origine(outil: dict) -> str:
    origine = outil["origine"]
    return f'<span class="origine {origine}">{e(ORIGINE.get(origine, origine))}</span>'


def est_a_rafraichir(b: dict, aujourd_hui: date) -> bool:
    v = b.get("verifie_le")
    if not v:
        return True
    try:
        return (aujourd_hui - date.fromisoformat(v)).days > SEUIL_FRAICHEUR_JOURS
    except ValueError:
        return True

FLECHES = {"haut": ("▲", "haut"), "bas": ("▼", "bas"), "reclasse": ("↔", "reclasse"), "hors_echelle": ("?", "hors-echelle")}


def marque_tendance(axe: str, fiche: dict | None, aujourd_hui: date, debut: str | None = None) -> str:
    """Marque courte sous un verdict d'axe : déplacement, sinon « nouveau » ; vide sans historique."""
    if not fiche:
        return ""
    suite = fiche["axes"].get(axe) or []
    m = hv.marque(axe, suite)
    if m:
        classe = FLECHES[m[0]][1]
        return f'<div class="tendance {classe}" title="{e(hv.parcours(suite))}">{e(m[1])}</div>'
    if hv.est_nouveau(fiche, aujourd_hui, debut):
        titre = hv.parcours(suite) or "première apparition"
        return f'<div class="tendance nouveau" title="{e(titre)}">nouveau · {e(fiche["apparu_le"])}</div>'
    return ""


def section_mouvements(historique: dict | None, outils: dict, aujourd_hui: date) -> str:
    """Section « Mouvements récents » (45 derniers jours) ; vide sans historique."""
    if not historique:
        return ""
    lignes = []
    for m in hv.mouvements_recents(historique, aujourd_hui):
        if m["outil"] not in outils:
            continue
        symbole, classe = FLECHES[m["sens"]]
        lignes.append(
            f'<tr><th scope="row">{lien_outil(outils[m["outil"]])}</th><td>{e(m["axe"])}</td>'
            f'<td>{e(m["avant"])} → {e(m["apres"])}</td><td><span class="tendance {classe}">{symbole}</span></td>'
            f'<td>{e(m["date"])}</td></tr>'
        )
    corps = "".join(lignes) or '<tr><td colspan="5">Aucun déplacement de verdict sur la période.</td></tr>'
    avert = []
    ecarts = hv.ecarts_avec_bilan(historique, {i: o["bilan"] for i, o in outils.items()})
    if ecarts:
        exemples = " ; ".join(ecarts[:5]) + (" …" if len(ecarts) > 5 else "")
        avert.append(
            f"Historique à régénérer : {len(ecarts)} verdict(s) du bilan actuel absents de la dernière photo "
            f"({e(exemples)}). Lancer <code>scripts/historique_verdicts.py</code> après le commit du bilan."
        )
    if historique.get("hors_echelle"):
        avert.append(f"{len(historique['hors_echelle'])} valeur(s) hors échelle dans l'historique : {e(' ; '.join(historique['hors_echelle'][:5]))}.")
    avert_html = "".join(f'<p class="petit avertissement-historique">{a}</p>' for a in avert)
    return f"""
<h3 class="sous-partie" id="mouvements-recents">Mouvements récents (45 derniers jours)</h3>
<p class="intro">Déplacements de verdict relevés dans l'historique du bilan (version {e(historique["genere_le"])}, {historique["versions"]} versions lues).</p>{avert_html}
<div class="defile"><table class="tableau-bilan" id="tableau-mouvements"><thead><tr><th scope="col">Outil</th><th scope="col">Axe</th><th scope="col">Avant → après</th><th scope="col">Sens</th><th scope="col">Date</th></tr></thead><tbody>{corps}</tbody></table></div>"""


def radar(donnees: dict, outils: dict, quadrant_de: dict) -> tuple[str, dict]:
    """Construit le SVG du radar et renvoie aussi le numéro attribué à chaque outil."""
    taille, centre, rayon = 980, 490, 460
    bornes = [0, 0.28, 0.52, 0.76, 1.0]
    parties = []
    for i in range(4, 0, -1):
        parties.append(f'<circle cx="{centre}" cy="{centre}" r="{rayon * bornes[i]:.0f}" class="anneau a{i}"/>')
    parties.append(f'<line x1="{centre - rayon}" y1="{centre}" x2="{centre + rayon}" y2="{centre}" class="axe"/>')
    parties.append(f'<line x1="{centre}" y1="{centre - rayon}" x2="{centre}" y2="{centre + rayon}" class="axe"/>')
    etiquettes = []
    for i, nom in enumerate(ANNEAUX):
        r = rayon * (bornes[i] + bornes[i + 1]) / 2 if i else 0
        largeur = 8 * len(nom) + 12
        etiquettes.append(
            f'<rect x="{centre - largeur / 2:.0f}" y="{centre - r - 11:.0f}" width="{largeur}" height="20" rx="10" class="fond-anneau"/>'
            f'<text x="{centre}" y="{centre - r + 4:.0f}" text-anchor="middle" class="nom-anneau">{e(nom)}</text>'
        )
    noms_quadrants = {q["id"]: q["nom"] for q in donnees["quadrants"]}
    coins = {"concevoir": (14, 26, "start"), "verifier": (taille - 14, 26, "end"),
             "couts": (14, taille - 12, "start"), "piloter": (taille - 14, taille - 12, "end")}
    for q, (x, y, ancre) in coins.items():
        parties.append(f'<text x="{x}" y="{y}" text-anchor="{ancre}" class="nom-quadrant">{e(noms_quadrants[q])}</text>')

    numeros: dict[str, int] = {}
    n = 0
    for q in ["concevoir", "verifier", "couts", "piloter"]:
        for anneau_index, anneau in enumerate(ANNEAUX):
            cellule = [o for o in outils.values() if quadrant_de[o["problemes"][0]] == q and o["verdict"] == anneau]
            debut, fin = ANGLES[q]
            marge = 20 if anneau_index == 0 else 8
            for i, o in enumerate(cellule):
                n += 1
                numeros[o["id"]] = n
                angle = math.radians(debut + marge + (i + 0.5) * (fin - debut - 2 * marge) / len(cellule))
                r_in, r_out = rayon * bornes[anneau_index], rayon * bornes[anneau_index + 1]
                fraction = (0.22, 0.5, 0.78, 0.36, 0.64)[i % 5] if anneau_index else (0.52, 0.84, 0.68)[i % 3]
                r = r_in + (r_out - r_in) * fraction
                x, y = centre + r * math.cos(angle), centre - r * math.sin(angle)
                classe = f'blip {CLASSE_VERDICT[anneau]} {o["origine"]}'
                gc = (o["bilan"].get("axes") or {}).get("clients_gc", "")
                gc_txt = f" | Clients GC : {gc}" if gc else ""
                titre = f'{n}. {o["nom"]} : {anneau} ({ORIGINE.get(o["origine"], o["origine"])}){gc_txt}'
                if o["origine"] == "natif":
                    forme = f'<rect x="{x - 9:.1f}" y="{y - 9:.1f}" width="18" height="18" rx="3"/>'
                else:
                    forme = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9.5"/>'
                parties.append(
                    f'<a href="#pb-{o["problemes"][0]}" class="{classe}"><title>{e(titre)}</title>{forme}'
                    f'<text x="{x:.1f}" y="{y + 3.5:.1f}" text-anchor="middle">{n}</text></a>'
                )
    parties.extend(etiquettes)
    svg = (
        f'<svg viewBox="0 0 {taille} {taille}" role="img" aria-label="Radar des outils par famille de problèmes et par verdict">'
        + "".join(parties)
        + "</svg>"
    )
    return svg, numeros


def legende_radar(donnees: dict, outils: dict, numeros: dict, quadrant_de: dict) -> str:
    blocs = []
    for q in donnees["quadrants"]:
        lignes = []
        for o in sorted((o for o in outils.values() if o["id"] in numeros and quadrant_de[o["problemes"][0]] == q["id"]),
                        key=lambda o: numeros[o["id"]]):
            alerte = ' <span class="badge ecarter" title="Alerte sécurité ou licence">!</span>' if o["bilan"].get("alerte") else ""
            lignes.append(f'<li><span class="num">{numeros[o["id"]]}</span> {lien_outil(o)} {badge(o["verdict"])} {etiquette_origine(o)}{alerte}</li>')
        blocs.append(f'<div class="legende-q"><h4>{e(q["nom"])}</h4><ol>{"".join(lignes)}</ol></div>')
    return '<div class="legendes">' + "".join(blocs) + "</div>"


def matrice(donnees: dict, outils: dict) -> str:
    ordre = [p["id"] for p in donnees["problemes"]]
    entete = "".join(f'<th scope="col"><span>{e(COURT[p])}</span></th>' for p in ordre)
    lignes = []
    for p in ordre:
        for o in (o for o in outils.values() if o["problemes"][0] == p):
            cellules = []
            for q in ordre:
                if q == o["problemes"][0]:
                    cellules.append(f'<td class="c principal {CLASSE_VERDICT[o["verdict"]]}" title="problème principal">●</td>')
                elif q in o["problemes"]:
                    cellules.append('<td class="c" title="problème secondaire">○</td>')
                else:
                    cellules.append('<td class="c"></td>')
            axes = o["bilan"].get("axes") or {}
            tags = [o["origine"].replace("liste-doc", "liste"), *etiquettes_filtre(o["bilan"])]
            if axes.get("clients_gc") in ("Adopter/Intégrer", "Tester"):
                tags.append("gc-top")
            if axes.get("collegues") in ("Adopter/Intégrer", "Tester"):
                tags.append("collegues-top")
            if o["bilan"].get("alerte"):
                tags.append("alerte")
            lignes.append(
                f'<tr data-tags="{" ".join(tags)}"><th scope="row">{lien_outil(o)} {etiquette_origine(o)}</th>'
                f'<td>{badge_decision(o)}</td><td>{badge_axe(axes.get("clients_gc"))}</td><td>{cellule_badges(o["bilan"])}</td>{"".join(cellules)}</tr>'
            )
    filtres = (
        '<div class="filtres" data-cible="matrice" role="group" aria-label="Filtrer les outils">'
        '<button data-filtre="tous" class="actif">Tous</button>'
        '<button data-filtre="liste">Listes veille</button>'
        '<button data-filtre="nouveau">Ajouts veille</button>'
        '<button data-filtre="natif">Natifs Anthropic</button>'
        '<button data-filtre="balayage">Balayage</button>'
        '<button data-filtre="gc-top">Clients GC (Adopter/Tester)</button>'
        '<button data-filtre="collegues-top">Collègues (Adopter/Tester)</button>'
        '<button data-filtre="alerte">Alertes sécu/licences</button>'
        + boutons_type_risque()
        + "</div>"
    )
    return (
        filtres
        + '<div class="defile"><table class="matrice" id="matrice"><thead><tr><th scope="col">Outil</th><th scope="col">Poste</th><th scope="col">Clients GC</th><th scope="col">Type · SPDX · Risque</th>'
        + entete
        + "</tr></thead><tbody>"
        + "".join(lignes)
        + "</tbody></table></div>"
    )


def classer(p: dict, outils: dict) -> dict:
    """Range les outils d'un problème selon la décision après les tests ; garde le « pourquoi » de la veille."""
    pourquoi = {x["outil"]: x["pourquoi"] for k in ("recommandes", "doute", "ecartes", "hors") for x in p[k]}
    for o in outils.values():
        if o["problemes"][0] == p["id"]:
            pourquoi.setdefault(o["id"], "")
    cible = {"Déjà en place": "recommandes", "Intégrer": "recommandes", "À trancher": "doute",
             "S'inspirer": "ecartes", "Écarter": "ecartes", "Hors périmètre": "hors"}
    colonnes: dict[str, list] = {"recommandes": [], "doute": [], "ecartes": [], "hors": []}
    for ident, texte in pourquoi.items():
        if ident in outils:
            colonnes[cible[outils[ident]["bilan"]["decision"]]].append({"outil": ident, "pourquoi": texte})
    return colonnes


def liste_verdicts(entrees: list, outils: dict) -> str:
    if not entrees:
        return '<p class="vide">Aucun.</p>'
    items = []
    for entree in entrees:
        o = outils[entree["outil"]]
        b = o["bilan"]
        axes = b.get("axes") or {}
        veille = f'<br>{e(entree["pourquoi"])}' if entree["pourquoi"] else ""
        meta_axes = ""
        if axes:
            meta_axes = (
                f'<div class="meta-axes">Clients GC : {badge_axe(axes.get("clients_gc"))} · '
                f'Collègues : {badge_axe(axes.get("collegues"))}</div>'
            )
        alerte_html = f'<div class="alerte-inline"><strong>Alerte :</strong> {e(b["alerte"])}</div>' if b.get("alerte") else ""
        apres = f'<span class="bilan"><b>Bilan ({e(b["preuve"])})</b> : {e(b["note"])}</span>'
        items.append(
            f'<li><strong>{lien_outil(o)}</strong> {badge_decision(o)} {etiquette_origine(o)}{meta_axes}{veille}{apres}{alerte_html}</li>'
        )
    return "<ul>" + "".join(items) + "</ul>"


def section_probleme(p: dict, outils: dict, existants: list) -> str:
    colonnes = classer(p, outils)
    nouveau = ' <span class="origine nouveau">problème nouveau</span>' if p.get("nouveau") else ""
    etat = "".join(f"<li>{e(x)}</li>" for x in p["etat_art"])
    outils_existants = ", ".join(e(x["nom"]) for x in existants if p["id"] in x["problemes"])
    hors = ""
    if colonnes["hors"]:
        hors = '<details class="hors-perimetre"><summary>Hors périmètre (poste perso)</summary>' + liste_verdicts(colonnes["hors"], outils) + "</details>"
    return f"""
<section class="probleme" id="pb-{p["id"]}">
  <h3>{e(p["nom"])}{nouveau}</h3>
  <p class="resume">{e(p["resume"])}</p>
  <div class="contexte-grille">
    <div class="carte"><h4>Le problème, d'après les sources</h4><p>{e(p["constat"])}</p></div>
    <div class="carte"><h4>État de l'art</h4><ul>{etat}</ul></div>
    <div class="carte toi"><h4>Chez toi & Clients</h4><p>{e(p["chez_toi"])}</p>{f'<p class="petit">Outils en place : {outils_existants}</p>' if outils_existants else ""}</div>
  </div>
  <div class="verdicts">
    <div class="col recommandes"><h4>Recommandés (poste)</h4>{liste_verdicts(colonnes["recommandes"], outils)}</div>
    <div class="col doute"><h4>À trancher</h4>{liste_verdicts(colonnes["doute"], outils)}</div>
    <div class="col ecartes"><h4>Écartés ou s'en inspirer (poste)</h4>{liste_verdicts(colonnes["ecartes"], outils)}</div>
  </div>
  {hors}
</section>"""


def bloc_alertes_securite(outils: dict) -> str:
    alertes = [o for o in outils.values() if o["bilan"].get("alerte") or (o["bilan"].get("conformite") or {}).get("risque") == "bloquant"]
    if not alertes:
        return ""
    ordre_risque = {"bloquant": 0, "vigilance": 1, "ok": 2}
    alertes.sort(key=lambda o: (ordre_risque.get((o["bilan"].get("conformite") or {}).get("risque", "ok"), 9), o["id"]))
    lignes = []
    for o in alertes:
        b = o["bilan"]
        conf = b.get("conformite") or {}
        axes = b.get("axes") or {}
        texte_alerte = b.get("alerte") or conf.get("note", "")
        lignes.append(
            f'<tr><td><strong>{lien_outil(o)}</strong></td>'
            f'<td>{badge_risque(conf)}</td>'
            f'<td>{badge_axe(axes.get("clients_gc"))}</td>'
            f'<td class="note">{e(texte_alerte)}</td></tr>'
        )
    return f"""
<h2 class="partie" id="alertes-securite">Alertes Sécurité, Supply-Chain & Licences ({len(alertes)})</h2>
<div class="bloc-alerte">
  <p>Points de vigilance critiques relevés lors de la contre-expertise multi-harnais et de la checklist Conformité 5 niveaux (CVE/CISA KEV/GHSA, doubles licences non-OSI, exclusions UE, télémétrie ou bugs destructifs).</p>
  <div class="defile"><table class="tableau-bilan"><thead><tr><th scope="col">Outil</th><th scope="col">Risque & Licence</th><th scope="col">Clients GC</th><th scope="col">Alerte vérifiée</th></tr></thead><tbody>{"".join(lignes)}</tbody></table></div>
</div>"""


def rapport_complet(chemin: Path) -> str:
    texte = chemin.read_text(encoding="utf-8")
    if texte.startswith("---"):
        texte = texte.split("---", 2)[2]
    texte = re.sub(r"^# .*\n", "", texte, count=1, flags=re.M)
    import markdown  # import tardif : les tests des badges n'ont pas besoin de la dépendance

    corps = markdown.markdown(texte, extensions=["tables", "sane_lists", "toc"])
    corps = re.sub(r"<tr>\s*<td>(\d+)</td>", r'<tr id="src-\1"><td>\1</td>', corps)
    corps = re.sub(r"\[(\d+)\]", r'<a class="cite" href="#src-\1">[\1]</a>', corps)
    corps = corps.replace("<table>", '<div class="defile"><table>').replace("</table>", "</table></div>")
    corps = re.sub(r"<h2 id=\"", '<h2 id="r-', corps)
    return corps


CSS = """
:root{--fond:#f7f7f5;--surface:#ffffff;--surface2:#f0efeb;--texte:#1d1d1f;--doux:#5b5b60;--trait:#dcdad3;--lien:#1f5fbf;
--adopter:#1f7a4d;--essayer:#2463b8;--evaluer:#a86200;--ecarter:#b3261e;--hors:#6b6b70;--accent:#5a3fc0;
--adopter-f:#e3f2ea;--essayer-f:#e4edf9;--evaluer-f:#fbefdc;--ecarter-f:#f9e3e1;--hors-f:#ececec}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--fond:#151517;--surface:#1e1e21;--surface2:#26262a;--texte:#ececee;--doux:#a5a5ab;--trait:#36363b;--lien:#8ab4ff;
--adopter:#5cc98f;--essayer:#78a9f0;--evaluer:#e2a64d;--ecarter:#f08a82;--hors:#9a9aa0;--accent:#a996ff;
--adopter-f:#16301f;--essayer-f:#172538;--evaluer-f:#33260f;--ecarter-f:#3a1a18;--hors-f:#2a2a2d}}
:root[data-theme="dark"]{--fond:#151517;--surface:#1e1e21;--surface2:#26262a;--texte:#ececee;--doux:#a5a5ab;--trait:#36363b;--lien:#8ab4ff;
--adopter:#5cc98f;--essayer:#78a9f0;--evaluer:#e2a64d;--ecarter:#f08a82;--hors:#9a9aa0;--accent:#a996ff;
--adopter-f:#16301f;--essayer-f:#172538;--evaluer-f:#33260f;--ecarter-f:#3a1a18;--hors-f:#2a2a2d}
*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:16px}
body{margin:0;background:var(--fond);color:var(--texte);font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:var(--lien)}
.page{display:grid;grid-template-columns:250px minmax(0,1fr);max-width:1460px;margin:0 auto}
nav.sommaire{position:sticky;top:0;align-self:start;height:100vh;overflow:auto;padding:24px 16px;border-right:1px solid var(--trait);font-size:14px}
nav.sommaire a{display:block;padding:3px 0;color:var(--doux);text-decoration:none}
nav.sommaire a:hover{color:var(--texte)}
nav.sommaire .niv2{padding-left:12px}
nav.sommaire h2{font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--doux);margin:16px 0 6px}
main{padding:32px 40px 80px;min-width:0}
header.titre h1{font-size:2rem;line-height:1.2;margin:0 0 6px}
header.titre p{color:var(--doux);margin:0}
.chiffres{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin:24px 0}
.chiffre{background:var(--surface);border:1px solid var(--trait);border-radius:10px;padding:12px 14px}
.chiffre.alerte-kpi{border-left:4px solid var(--ecarter)}
.chiffre b{display:block;font-size:1.6rem;line-height:1.2}
.chiffre span{color:var(--doux);font-size:14px}
h2.partie{font-size:1.5rem;margin:56px 0 8px;padding-top:8px;border-top:2px solid var(--trait)}
.intro{color:var(--doux);max-width:78ch}
.essentiel{background:var(--surface);border:1px solid var(--trait);border-left:4px solid var(--accent);border-radius:10px;padding:16px 20px}
.essentiel li{margin:6px 0}
.bloc-alerte{background:var(--surface);border:1px solid var(--ecarter);border-left:4px solid var(--ecarter);border-radius:10px;padding:16px 20px}
.alerte-inline{margin-top:6px;padding:6px 10px;border-radius:6px;background:var(--ecarter-f);color:var(--ecarter);font-size:13px}
.meta-axes{margin-top:4px;font-size:12px;color:var(--doux)}
.projets-pills{margin-top:4px;display:flex;gap:4px;flex-wrap:wrap}
.pill-projet{font-size:11px;padding:0 6px;border-radius:4px;background:var(--surface2);border:1px solid var(--trait);color:var(--doux)}
.quadrants{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.quadrant{background:var(--surface);border:1px solid var(--trait);border-radius:12px;padding:16px}
.quadrant h3{margin:0 0 10px;font-size:1.1rem}
.pb-carte{display:block;text-decoration:none;color:inherit;border:1px solid var(--trait);border-radius:8px;padding:10px 12px;margin:8px 0;background:var(--surface2)}
.pb-carte:hover{border-color:var(--accent)}
.pb-carte b{display:block}
.pb-carte small{color:var(--doux)}
.compte{display:flex;gap:6px;flex-wrap:wrap;margin-top:6px}
.badge{display:inline-block;font-size:12px;font-weight:600;padding:1px 8px;border-radius:999px;white-space:nowrap}
.badge.adopter{background:var(--adopter-f);color:var(--adopter)}
.badge.essayer{background:var(--essayer-f);color:var(--essayer)}
.badge.evaluer{background:var(--evaluer-f);color:var(--evaluer)}
.badge.ecarter{background:var(--ecarter-f);color:var(--ecarter)}
.badge.hors{background:var(--hors-f);color:var(--hors)}
.badge.implemente{background:var(--adopter-f);color:var(--adopter);border:1px solid var(--adopter);text-decoration:none}
.badge.type{background:var(--surface2);color:var(--texte);border:1px solid var(--trait)}
.badge.spdx{background:var(--surface);color:var(--texte);border:1px solid var(--texte);font-family:ui-monospace,Consolas,monospace;font-size:11.5px}
.badge.spdx.permissive{border-color:var(--adopter);color:var(--adopter)}
.badge.spdx.copyleft-faible{border-color:var(--essayer);color:var(--essayer)}
.badge.spdx.copyleft-fort{border-color:var(--evaluer);color:var(--evaluer)}
.badge.spdx.inconnue{border-color:var(--hors);color:var(--hors)}
.badge.spdx.restrictive{background:var(--ecarter-f);border-color:var(--ecarter);color:var(--ecarter)}
.badges{display:flex;gap:4px;flex-wrap:wrap;min-width:170px}
.barre-inclusion{background:var(--surface);border:1px solid var(--trait);border-left:4px solid var(--accent);border-radius:10px;padding:12px 18px;margin:16px 0}
.barre-inclusion h2{font-size:1.05rem;margin:0 0 6px}
.barre-inclusion h4{margin:0 0 2px;font-size:13px;text-transform:uppercase;letter-spacing:.04em;color:var(--doux)}
.barre-inclusion .deux{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px 24px;font-size:14px}
.barre-inclusion ul{margin:0;padding-left:18px}
.barre-inclusion p{margin:6px 0 0}
.origine{display:inline-block;font-size:11px;padding:0 6px;border:1px solid var(--trait);border-radius:4px;color:var(--doux);white-space:nowrap}
.origine.nouveau{border-color:var(--accent);color:var(--accent)}
.origine.natif{border-color:var(--essayer);color:var(--essayer)}
.origine.balayage{border-color:var(--evaluer);color:var(--evaluer)}
.radar-bloc{display:grid;grid-template-columns:1fr;gap:24px}
.radar-bloc svg{width:100%;max-width:960px;margin:0 auto;display:block;height:auto;background:var(--surface);border:1px solid var(--trait);border-radius:12px}
.anneau{fill:none;stroke:var(--trait);stroke-width:1.5}
.anneau.a1{fill:var(--adopter-f)}.anneau.a2{fill:var(--essayer-f)}.anneau.a3{fill:var(--evaluer-f)}.anneau.a4{fill:var(--ecarter-f)}
.axe{stroke:var(--trait);stroke-width:2}
.nom-anneau{font-size:13px;fill:var(--texte);font-weight:600}
.fond-anneau{fill:var(--surface);opacity:.9;stroke:var(--trait)}
.nom-quadrant{font-size:17px;font-weight:700;fill:var(--texte)}
.blip circle,.blip rect{stroke-width:2}
.blip text{font-size:9.5px;font-weight:700;pointer-events:none}
.blip.adopter circle,.blip.adopter rect{fill:var(--adopter);stroke:var(--adopter)}
.blip.essayer circle,.blip.essayer rect{fill:var(--essayer);stroke:var(--essayer)}
.blip.evaluer circle,.blip.evaluer rect{fill:var(--evaluer);stroke:var(--evaluer)}
.blip.ecarter circle,.blip.ecarter rect{fill:var(--ecarter);stroke:var(--ecarter)}
.blip text{fill:#fff}
.blip.nouveau circle,.blip.balayage circle{fill:var(--surface)}
.blip.nouveau.adopter text,.blip.balayage.adopter text{fill:var(--adopter)}.blip.nouveau.essayer text,.blip.balayage.essayer text{fill:var(--essayer)}.blip.nouveau.evaluer text,.blip.balayage.evaluer text{fill:var(--evaluer)}.blip.nouveau.ecarter text,.blip.balayage.ecarter text{fill:var(--ecarter)}
.legende-formes{display:flex;gap:16px;flex-wrap:wrap;font-size:14px;color:var(--doux);margin:8px 0}
.legendes{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px 24px;font-size:14px}
.legende-q h4{margin:0 0 4px}
.legende-q ol{list-style:none;margin:0;padding:0}
.legende-q li{padding:2px 0}
.num{display:inline-block;min-width:26px;font-weight:700;color:var(--doux)}
.filtres{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0}
.filtres button{font:inherit;font-size:13px;padding:4px 11px;border-radius:999px;border:1px solid var(--trait);background:var(--surface);color:var(--texte);cursor:pointer}
.filtres button.actif{background:var(--accent);border-color:var(--accent);color:#fff}
.defile{overflow-x:auto;-webkit-overflow-scrolling:touch;max-width:100%}
table{border-collapse:collapse;font-size:14px;background:var(--surface)}
th,td{border:1px solid var(--trait);padding:6px 8px;vertical-align:top;text-align:left}
thead th{background:var(--surface2);position:sticky;top:0}
.matrice th[scope=row]{min-width:240px;font-weight:400}
.matrice thead th span{writing-mode:vertical-rl;transform:rotate(180deg);white-space:nowrap;font-size:13px}
.matrice td.c{text-align:center;width:34px;color:var(--doux)}
.matrice td.principal.adopter{color:var(--adopter)}.matrice td.principal.essayer{color:var(--essayer)}.matrice td.principal.evaluer{color:var(--evaluer)}.matrice td.principal.ecarter{color:var(--ecarter)}.matrice td.principal.hors{color:var(--hors)}
.probleme{background:var(--surface);border:1px solid var(--trait);border-radius:12px;padding:20px;margin:20px 0}
.probleme h3{margin:0;font-size:1.25rem}
.probleme .resume{color:var(--doux);margin:4px 0 12px}
.contexte-grille{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.carte{background:var(--surface2);border-radius:8px;padding:12px 14px;font-size:15px}
.carte h4,.col h4{margin:0 0 6px;font-size:14px;text-transform:uppercase;letter-spacing:.04em;color:var(--doux)}
.carte ul{margin:0;padding-left:18px}
.carte.toi{border-left:3px solid var(--accent)}
.petit{font-size:12px;color:var(--doux)}
.tendance{font-size:12px;color:var(--doux);margin-top:2px}
.tendance.haut{color:var(--adopter)}.tendance.bas{color:var(--ecarter)}.tendance.reclasse{color:var(--evaluer)}
.tendance.nouveau{color:var(--accent);font-weight:600}.tendance.fige{color:var(--evaluer)}.tendance.hors-echelle{color:var(--doux);font-style:italic}
.verdicts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:14px}
.col{border-radius:8px;padding:12px 14px;font-size:15px}
.col ul{margin:0;padding-left:18px}.col li{margin:0 0 10px}
.col.recommandes{background:var(--adopter-f)}.col.recommandes h4{color:var(--adopter)}
.col.doute{background:var(--evaluer-f)}.col.doute h4{color:var(--evaluer)}
.col.ecartes{background:var(--ecarter-f)}.col.ecartes h4{color:var(--ecarter)}
.vide{color:var(--doux);font-style:italic;margin:0}
.bilan{display:block;margin-top:4px;font-size:14px;border-left:2px solid var(--accent);padding-left:8px}
.statut-ouvert{font-size:11px;color:var(--evaluer);white-space:nowrap}
.tableau-bilan td.note{min-width:290px}
.tableau-bilan td:first-child{min-width:170px}
.non-classe{color:var(--doux)}.plus-proche{font-size:12px;color:var(--doux)}
.badge.non-classe{background:transparent;border:1px solid var(--doux)}
.avertissements-reperes{font-size:14px;color:var(--doux)}
.oui{color:var(--adopter);font-weight:700}.non{color:var(--doux)}
h3.sous-partie{font-size:1.2rem;margin:32px 0 6px}
details.hors-perimetre{margin-top:10px;font-size:15px}
details summary{cursor:pointer;color:var(--doux)}
.nouveautes{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.nouveautes .carte ul{padding-left:18px}
.nouveautes li{margin:6px 0}
.rapport{background:var(--surface);border:1px solid var(--trait);border-radius:12px;padding:24px 28px;max-width:100%}
.rapport h2{font-size:1.3rem;margin-top:36px}
.rapport p,.rapport li{max-width:85ch}
.rapport table{font-size:13px}
a.cite{font-size:.8em;text-decoration:none;vertical-align:super}
tr:target{background:var(--evaluer-f)}
.theme{position:fixed;right:16px;bottom:16px;font:inherit;font-size:13px;padding:6px 12px;border-radius:999px;border:1px solid var(--trait);background:var(--surface);color:var(--texte);cursor:pointer}
@media (max-width:1100px){.radar-bloc{grid-template-columns:1fr}.contexte-grille,.verdicts{grid-template-columns:1fr}}
@media (max-width:860px){.page{grid-template-columns:minmax(0,1fr)}nav.sommaire{position:static;height:auto;border-right:0;border-bottom:1px solid var(--trait)}
nav.sommaire .niv2{display:none}header.titre h1{font-size:1.5rem}
main{padding:20px 16px 60px}.quadrants,.nouveautes,.legendes{grid-template-columns:1fr}.rapport{padding:16px}}
@media print{nav.sommaire,.theme,.filtres{display:none}.page{display:block}main{padding:0}.probleme,.quadrant{break-inside:avoid}}
"""

JS = """
(function(){
  var racine=document.documentElement;
  try{var t=localStorage.getItem('theme');if(t)racine.setAttribute('data-theme',t);}catch(e){}
  document.querySelector('.theme').addEventListener('click',function(){
    var sombre=racine.getAttribute('data-theme')==='dark'||(!racine.getAttribute('data-theme')&&matchMedia('(prefers-color-scheme: dark)').matches);
    var t=sombre?'light':'dark';racine.setAttribute('data-theme',t);try{localStorage.setItem('theme',t);}catch(e){}
  });
  document.querySelectorAll('.filtres').forEach(function(groupe){
    groupe.querySelectorAll('button').forEach(function(b){
      b.addEventListener('click',function(){
        groupe.querySelectorAll('button').forEach(function(x){x.classList.remove('actif');});
        b.classList.add('actif');var f=b.dataset.filtre;
        document.querySelectorAll('#'+groupe.dataset.cible+' tbody tr').forEach(function(tr){
          var vu=f==='tous'||tr.dataset.tags.split(' ').indexOf(f)>=0;
          tr.style.display=vu?'':'none';
        });
      });
    });
  });
})();
"""


CHEMIN_CLASSEMENTS = Path("data") / "classements-publics.json"
SEUIL_EGALITE_POINTS = 3.0


def charger_classements(racine: Path = RACINE) -> dict | None:
    chemin = racine / CHEMIN_CLASSEMENTS
    if not chemin.exists():
        return None
    return json.loads(chemin.read_text(encoding="utf-8"))


def pct(score: float) -> str:
    """Taux (0 à 1) en pourcentage ; une valeur hors bornes (ex. 65.8 au lieu de 0.658) n'est jamais affichée telle quelle."""
    if isinstance(score, bool) or not isinstance(score, (int, float)) or not 0 <= score <= 1:
        return "valeur invalide"
    return f"{score * 100:.1f}".replace(".", ",") + " %"


def points(ecart: float) -> str:
    """Écart en points pour l'affichage : 1,9 ; 2,96 (jamais arrondi à 3,0)."""
    return f"{ecart:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def egalites(configs: list[dict]) -> list[tuple[str, str, float]]:
    """Paires de configurations classées de la même version du benchmark à moins de 3 points d'écart : (a, b, écart en points).

    L'écart brut est comparé au seuil (marge de 1e-9 contre le bruit des flottants) ; l'arrondi ne sert qu'à l'affichage.
    """
    classees = [c for c in configs if c["terminal_bench"].get("statut") == "classe"]
    paires = []
    for i, a in enumerate(classees):
        for b in classees[i + 1 :]:
            if a["terminal_bench"].get("version") != b["terminal_bench"].get("version"):
                continue
            ecart = abs(a["terminal_bench"]["score"] - b["terminal_bench"]["score"]) * 100
            if ecart < SEUIL_EGALITE_POINTS - 1e-9:
                paires.append((a["modele"], b["modele"], round(ecart, 2)))
    return paires


def normaliser(nom: str) -> str:
    return "".join(ch for ch in nom.lower() if ch.isalnum())


def differences(config: dict, pp: dict, version_ref: str | None) -> str:
    """Ce qui distingue le « plus proche » de la configuration testée, d'après les champs harnais, modele et version."""
    if not pp.get("harnais") or not pp.get("modele"):
        return "différence non établie"
    ecarts = []
    if normaliser(pp["harnais"]) != normaliser(config["harnais"]):
        ecarts.append("autre harnais")
    if normaliser(pp["modele"]) != normaliser(config["modele"]):
        ecarts.append("autre version du modèle")
    if version_ref and pp.get("version") != version_ref:
        ecarts.append("autre version du benchmark")
    return ", ".join(ecarts) or "différence non établie"


def trouver_dossier(ident: str, dossiers: list[str]) -> str | None:
    """Dossier de `tests-pratiques/` d'un test : nom exact ou `<ident>-…` (T1 ne prend pas T10, T13 ne prend pas T13bis)."""
    return next((d for d in dossiers if d == ident or d.startswith(ident + "-")), None)


def liens_tests(config: dict, dossiers: list[str]) -> str:
    liens = []
    for t in config["tests_maison"]:
        for ident in t["test"].split("/"):
            dossier = trouver_dossier(ident, dossiers)
            liens.append(f'<a href="../tests-pratiques/{e(dossier)}/">{e(ident)}</a>' if dossier else e(ident))
    return ", ".join(liens)


def cellule_score(config: dict, version_ref: str | None) -> str:
    tb = config["terminal_bench"]
    if tb.get("statut") == "classe":
        bas, haut = tb["ic95"]
        return (
            f'<b>{pct(tb["score"])}</b> <span class="plus-proche">IC95 {pct(bas)} à {pct(haut)} · '
            f'version {e(tb["version"])}</span>'
        )
    pp = tb.get("plus_proche")
    if not pp:
        return '<span class="non-classe">aucun</span>'
    marque = differences(config, pp, version_ref)
    return (
        f'<span class="plus-proche">({pct(pp["score"])}, {e(pp["libelle_page"])}, '
        f'version {e(pp["version"])} : {marque})</span>'
    )


def ligne_repere(config: dict, dossiers: list[str], version_ref: str | None) -> str:
    tb = config["terminal_bench"]
    premier = config["tests_maison"][0]
    reste = len(config["tests_maison"]) - 1
    resultat = f'{premier["test"]} : {premier["resultat"]}' + (f" (+{reste} autres tests)" if reste else "")
    statut = (
        '<span class="badge adopter">classé</span>'
        if tb.get("statut") == "classe"
        else '<span class="badge non-classe">non classé</span>'
    )
    return (
        f'<tr><th scope="row">{e(config["harnais"])} + {e(config["modele"])}</th>'
        f'<td>{liens_tests(config, dossiers)}</td><td class="note">{e(resultat)}</td>'
        f"<td>{cellule_score(config, version_ref)}</td><td>{statut}</td></tr>"
    )


def section_reperes(classements: dict | None, dossiers: list[str]) -> str:
    """Section « Repères publics (Terminal-Bench) » ; vide si le fichier de données est absent."""
    if not classements:
        return ""
    configs = classements["configurations"]
    versions = [c["terminal_bench"]["version"] for c in configs if c["terminal_bench"].get("statut") == "classe"]
    version_ref = max(set(versions), key=versions.count) if versions else None
    lignes = "".join(ligne_repere(c, dossiers, version_ref) for c in configs)
    egal = egalites(configs)
    if egal:
        phrase = " ".join(
            f"{e(a)} et {e(b)} sont à {points(ecart)} point{'s' if ecart >= 2 else ''} d'écart, donc à égalité."
            for a, b, ecart in egal
        )
    else:
        phrase = "Aucune égalité entre configurations classées."
    avert = "".join(f"<li>{e(a)}</li>" for a in classements.get("avertissements", []))
    return f"""
<h3 class="sous-partie" id="reperes-publics">Repères publics (Terminal-Bench)</h3>
<p class="intro">Score public de chaque couple harnais + modèle mesuré dans les tests pratiques, relevé le {e(classements["collecte_le"])}, avec une correspondance stricte (même harnais, même version de modèle). Deux scores de la même version du benchmark à moins de 3 points d'écart sont à égalité.</p>
<div class="defile"><table class="tableau-bilan"><thead><tr><th scope="col">Configuration</th><th scope="col">Tests maison</th><th scope="col">Résultat maison</th><th scope="col">Score public</th><th scope="col">Statut</th></tr></thead><tbody>{lignes}</tbody></table></div>
<p><b>Égalités :</b> {phrase}</p>
<ul class="avertissements-reperes">{avert}</ul>"""


def partie_bilan(
    bilan: dict,
    donnees: dict,
    outils: dict,
    aujourd_hui: date,
    historique: dict | None = None,
    dossiers: list[str] | None = None,
    demos: set[str] | None = None,
) -> str:
    """Partie « Après les tests & Contre-expertise 3 axes »."""
    dossiers = dossiers_tests() if dossiers is None else dossiers
    demos = fiches_demos() if demos is None else demos
    setup = "".join(
        f'<tr><th scope="row">{e(s["domaine"])}</th><td>{e(s["garder"])}</td><td>{e(s["changer"])}</td><td>{e(s["ne_pas"])}</td></tr>'
        for s in bilan["setup"]
    )
    duels = "".join(
        f'<tr><th scope="row">{e(d["nom"])}</th><td>{e(d["candidats"])}</td><td>{e(d["meilleur"])}</td>'
        f'<td>{"<span class=oui>oui</span>" if d["strict"] else "<span class=non>non</span>"}</td>'
        f'<td class="note">{e(d["explication"])}</td><td>{e(d["preuve"])}</td></tr>'
        for d in bilan["duels"]
    )
    noms_pb = {p["id"]: COURT[p["id"]] for p in donnees["problemes"]}
    fiches = (historique or {}).get("outils", {})
    debut = (historique or {}).get("debut")
    ont_bouge = {m["outil"] for m in hv.mouvements_recents(historique, aujourd_hui)} if historique else set()
    lignes = []
    for p in donnees["problemes"]:
        for o in (o for o in outils.values() if o["problemes"][0] == p["id"]):
            b = o["bilan"]
            axes = b.get("axes") or {}
            conf = b.get("conformite") or {}
            projets = b.get("projets_cibles") or []
            tags = [DECISIONS[b["decision"]][1], b["statut"], *etiquettes_filtre(b)]
            if b["decision"] in ("Déjà en place", "Intégrer"):
                tags.append("garder")
            if axes.get("clients_gc") in ("Adopter/Intégrer", "Tester"):
                tags.append("gc-top")
            if axes.get("collegues") in ("Adopter/Intégrer", "Tester"):
                tags.append("collegues-top")
            if b.get("alerte") or conf.get("risque") == "bloquant":
                tags.append("alerte")
            if est_a_rafraichir(b, aujourd_hui):
                tags.append("a-rafraichir")
            demo = demo_implemente(o["id"], b, dossiers, demos)
            if demo:
                tags.append("implemente")
            fiche = fiches.get(o["id"])
            if fiche and (hv.est_nouveau(fiche, aujourd_hui, debut) or o["id"] in ont_bouge):
                tags.append("nouveau-bouge")

            projets_html = ""
            if projets:
                projets_html = '<div class="projets-pills">' + "".join(f'<span class="pill-projet">{e(pr)}</span>' for pr in projets) + "</div>"
            verifie = b.get("verifie_le") or bilan.get("date", "")
            alerte_html = f'<div class="alerte-inline"><strong>Alerte :</strong> {e(b["alerte"])}</div>' if b.get("alerte") else ""
            fige = ""
            if historique and est_a_rafraichir(b, aujourd_hui) and b.get("verifie_le"):
                fige = f'<div class="tendance fige">non réévalué depuis la vague du {e(b["verifie_le"])}</div>'
            conf_note = f'<div class="petit">Conformité : {e(conf["note"])}</div>' if conf.get("note") else ""
            if conf.get("licence"):
                conf_note = f'<div class="petit">Licence : {e(conf["licence"])}</div>' + conf_note

            lignes.append(
                f'<tr data-tags="{" ".join(tags)}">'
                f'<td>{lien_outil(o)} {etiquette_origine(o)}{projets_html}</td>'
                f'<td>{e(noms_pb[p["id"]])}</td>'
                f'<td>{badge_decision(o)}{marque_tendance(hv.AXE_PERSO, fiche, aujourd_hui, debut)}</td>'
                f'<td>{badge_axe(axes.get("clients_gc"))}{marque_tendance("clients_gc", fiche, aujourd_hui, debut)}</td>'
                f'<td>{badge_axe(axes.get("collegues"))}{badge_implemente(demo)}{marque_tendance("collegues", fiche, aujourd_hui, debut)}</td>'
                f'<td>{cellule_badges(b)}</td>'
                f'<td>{e(b["preuve"])}<div class="petit">{e(verifie)}</div>{fige}</td>'
                f'<td class="note">{e(b["note"])}{conf_note}{alerte_html}</td></tr>'
            )
    filtres = (
        '<div class="filtres" data-cible="tableau-outils" role="group" aria-label="Filtrer le bilan">'
        '<button data-filtre="tous" class="actif">Tous</button>'
        '<button data-filtre="garder">Poste : intégrer / en place</button>'
        '<button data-filtre="gc-top">Clients GC : adopter / tester</button>'
        '<button data-filtre="collegues-top">Collègues : à transmettre</button>'
        '<button data-filtre="implemente" title="Collègues Adopter/Intégrer avec une démo reproductible">Implémenté</button>'
        '<button data-filtre="alerte">Alertes sécu / licences</button>'
        '<button data-filtre="inspirer">S\'en inspirer</button>'
        '<button data-filtre="trancher">À trancher</button>'
        '<button data-filtre="ecarter">Écartés (poste)</button>'
        '<button data-filtre="ouvert">Encore ouverts</button>'
        '<button data-filtre="a-rafraichir">À rafraîchir (&gt;45j)</button>'
        + ('<button data-filtre="nouveau-bouge">Nouveau / a bougé</button>' if historique else "")
        + boutons_type_risque()
        + "</div>"
    )
    total = len(outils)
    conclus = sum(1 for o in outils.values() if o["bilan"]["statut"] == "conclu")
    par_decision = {d: sum(1 for o in outils.values() if o["bilan"]["decision"] == d) for d in DECISIONS}
    puces = "".join(f'<span class="badge {DECISIONS[d][0]}">{n} {e(d)}</span> ' for d, n in par_decision.items() if n)
    ouverts = "".join(
        f'<tr><th scope="row">{e(t["test"])}</th><td>{e(t["manque"])}</td><td>{e(t["elargir"])}</td></tr>' for t in bilan["tests_ouverts"]
    )
    reperes = section_reperes(charger_classements(), dossiers)
    return f"""
<p class="intro">Bilan actualisé le {e(bilan["date"])} (tests pratiques T1–T20 + contre-expertise multi-harnais sur 3 axes : poste/projets, clients Grands Comptes contraints, collègues). {conclus} décisions sur {total} sont conclues côté poste ; les filtres ci-dessous permettent d'isoler directement les recommandations Clients Grands Comptes, Collègues et les alertes sécurité/licences.</p>
<p>{puces}</p>
<h3 class="sous-partie" id="setup">Ta configuration recommandée (Axe 1 — Poste)</h3>
<div class="defile"><table class="tableau-bilan"><thead><tr><th scope="col">Domaine</th><th scope="col">Garder</th><th scope="col">Ajouter ou changer</th><th scope="col">Ne pas faire</th></tr></thead><tbody>{setup}</tbody></table></div>
<h3 class="sous-partie" id="duels">Concurrents : y a-t-il un gagnant strict ?</h3>
<p class="intro">« Strictement meilleur » : au moins aussi bon sur la qualité mesurée et moins cher, ou meilleur à coût égal, sur tes données.</p>
<div class="defile"><table class="tableau-bilan"><thead><tr><th scope="col">Besoin</th><th scope="col">Candidats</th><th scope="col">Meilleur</th><th scope="col">Strict ?</th><th scope="col">Pourquoi</th><th scope="col">Preuve</th></tr></thead><tbody>{duels}</tbody></table></div>
<h3 class="sous-partie" id="outil-par-outil">Outil par outil — Grille 3 axes &amp; Conformité ({total} outils)</h3>
{filtres}
<div class="defile"><table class="tableau-bilan" id="tableau-outils"><thead><tr><th scope="col">Outil &amp; Projets</th><th scope="col">Problème</th><th scope="col">Poste / Projets</th><th scope="col">Clients GC</th><th scope="col">Collègues</th><th scope="col">Type · SPDX · Risque</th><th scope="col">Preuve &amp; Date</th><th scope="col">Synthèse &amp; Conformité</th></tr></thead><tbody>{"".join(lignes)}</tbody></table></div>
{section_mouvements(historique, outils, aujourd_hui)}
{reperes}
<h3 class="sous-partie" id="tests-ouverts">Tests encore peu concluants</h3>
<div class="defile"><table class="tableau-bilan"><thead><tr><th scope="col">Test</th><th scope="col">Ce qui manque</th><th scope="col">Pour l'élargir</th></tr></thead><tbody>{ouverts}</tbody></table></div>"""


def main() -> None:
    dossier, sortie = Path(sys.argv[1]), Path(sys.argv[2])
    donnees = json.loads((RACINE / "synthese" / "donnees.json").read_text(encoding="utf-8"))
    bilan = json.loads((RACINE / "synthese" / "bilan.json").read_text(encoding="utf-8"))
    outils = {o["id"]: o for o in donnees["outils"]}
    manquants = set(outils) ^ set(bilan["outils"])
    if manquants:
        sys.exit(f"bilan.json et donnees.json ne couvrent pas les mêmes outils : {sorted(manquants)}")
    for o in outils.values():
        o["verdict_veille"] = o["verdict"]
        o["bilan"] = bilan["outils"][o["id"]]
        o["verdict"] = anneau_final(o["bilan"])
    quadrant_de = {p["id"]: p["quadrant"] for p in donnees["problemes"]}
    au_radar = {k: o for k, o in outils.items() if o["verdict"] in ANNEAUX}
    svg, numeros = radar(donnees, au_radar, quadrant_de)

    aujourd_hui = date.today()
    historique = hv.charger(RACINE)
    nb_gc_top = sum(1 for o in outils.values() if (o["bilan"].get("axes") or {}).get("clients_gc") in ("Adopter/Intégrer", "Tester"))
    nb_col_top = sum(1 for o in outils.values() if (o["bilan"].get("axes") or {}).get("collegues") in ("Adopter/Intégrer", "Tester"))
    nb_alertes = sum(
        1 for o in outils.values()
        if o["bilan"].get("alerte") or (o["bilan"].get("conformite") or {}).get("risque") == "bloquant"
    )
    chiffres = [
        (str(len(outils)), "outils, modèles et pratiques évalués", False),
        (str(len(donnees["problemes"])), "problèmes, en 4 familles", False),
        (str(len(bilan["tests"])), "tests pratiques sur tes dépôts", False),
        (str(nb_gc_top), "recommandés / à tester Clients GC", False),
        (str(nb_col_top), "à transmettre aux collègues", False),
        (str(nb_alertes), "alertes sécurité / licences actives", nb_alertes > 0),
    ]
    bloc_chiffres = "".join(
        f'<div class="chiffre{" alerte-kpi" if est_alerte else ""}"><b>{e(a)}</b><span>{e(b)}</span></div>'
        for a, b, est_alerte in chiffres
    )

    cartes_quadrants = []
    for q in donnees["quadrants"]:
        cartes = []
        for p in (p for p in donnees["problemes"] if p["quadrant"] == q["id"]):
            colonnes = classer(p, outils)
            gc_pb = sum(
                1 for o in outils.values()
                if o["problemes"][0] == p["id"] and (o["bilan"].get("axes") or {}).get("clients_gc") in ("Adopter/Intégrer", "Tester")
            )
            compte = (
                f'<span class="badge adopter">{len(colonnes["recommandes"])} poste</span>'
                f'<span class="badge essayer">{gc_pb} clients GC</span>'
                f'<span class="badge evaluer">{len(colonnes["doute"])} à trancher</span>'
                f'<span class="badge ecarter">{len(colonnes["ecartes"])} écartés/inspi</span>'
            )
            nouveau = ' <span class="origine nouveau">nouveau</span>' if p.get("nouveau") else ""
            cartes.append(f'<a class="pb-carte" href="#pb-{p["id"]}"><b>{e(p["nom"])}{nouveau}</b><small>{e(p["resume"])}</small><div class="compte">{compte}</div></a>')
        cartes_quadrants.append(f'<div class="quadrant"><h3>{e(q["nom"])}</h3>{"".join(cartes)}</div>')

    sections = "".join(section_probleme(p, outils, donnees["existants"]) for p in donnees["problemes"])

    nouveaux_pb = "".join(f'<li><strong>{e(x["nom"])}</strong> : {e(x["detail"])}</li>' for x in donnees["nouveaux_problemes"])
    nouvelles_ressources = []
    for p in donnees["problemes"]:
        ajoutes = [o for o in outils.values() if o["origine"] in ("nouveau", "natif", "balayage") and o["problemes"][0] == p["id"]]
        if ajoutes:
            items = ", ".join(f'{lien_outil(o)} {badge(o["verdict"])}' for o in ajoutes)
            nouvelles_ressources.append(f'<li><strong>{e(p["nom"])}</strong> : {items}</li>')
    sources = "".join(
        f'<li><a href="{e(s["url"])}" target="_blank" rel="noopener">{e(s["nom"])}</a> : {e(s["apport"])}</li>'
        for s in donnees["nouvelles_sources"]
    )

    rapport = rapport_complet(dossier / "research.md")
    titres_rapport = re.findall(r'<h2 id="(r-[^"]+)">(.*?)</h2>', rapport)
    nav_rapport = "".join(f'<a class="niv2" href="#{i}">{re.sub("<[^>]+>", "", t)}</a>' for i, t in titres_rapport)
    nav_problemes = "".join(f'<a class="niv2" href="#pb-{p["id"]}">{e(p["nom"])}</a>' for p in donnees["problemes"])

    essentiel = "<ul>" + "".join(f"<li>{x}</li>" for x in bilan["essentiel"]) + "</ul>"
    section_alertes = bloc_alertes_securite(outils)

    page = f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Veille agents de code (v0.3 — 3 axes)</title>
<meta name="description" content="Synthèse visuelle 3 axes (poste/projets, clients Grands Comptes, collègues), alertes sécurité/licences et rapport complet — mis à jour le {e(bilan["date"])}.">
<style>{CSS}</style>
</head>
<body>
<div class="page">
<nav class="sommaire" aria-label="Sommaire">
  <h2>Synthèse v0.3</h2>
  <a href="#essentiel">L'essentiel</a>
  {('<a href="#alertes-securite">Alertes sécu &amp; licences</a>' if section_alertes else '')}
  <a href="#apres-tests">0. Bilan 3 axes &amp; tests</a>
  <a class="niv2" href="#setup">Configuration poste</a>
  <a class="niv2" href="#duels">Concurrents</a>
  <a class="niv2" href="#outil-par-outil">Outil par outil (3 axes)</a>
  {('<a class="niv2" href="#mouvements-recents">Mouvements récents</a>' if historique else '')}
  <a class="niv2" href="#tests-ouverts">Tests peu concluants</a>
  <a href="#categories">1. Catégories de problèmes</a>
  <a href="#radar">2. Le radar</a>
  <a href="#carte">3. Matrice outils × problèmes</a>
  <a href="#problemes">4. Problème par problème</a>
  {nav_problemes}
  <a href="#nouveautes">5. Ajouts de la veille</a>
  <h2>Rapport initial (24/10)</h2>
  <a href="#rapport">Rapport</a>
  {nav_rapport}
</nav>
<main>
<header class="titre">
  <h1>{e(donnees["titre"])}</h1>
  <p>Dispositif v0.3 actualisé le {e(bilan["date"])} — double harnais (Claude Code + Antigravity), grille 3 axes : poste/projets Windows 11, clients Grands Comptes contraints (Copilot, Claude Enterprise, Antigravity, Kilo Code) et montée en compétence collègues.</p>
</header>
<div class="chiffres">{bloc_chiffres}</div>

{barre_inclusion()}

<h2 class="partie" id="essentiel">L'essentiel</h2>
<div class="essentiel">{essentiel}</div>

{section_alertes}

<h2 class="partie" id="apres-tests">0. Bilan 3 axes &amp; Après les tests</h2>
{partie_bilan(bilan, donnees, outils, aujourd_hui, historique)}

<h2 class="partie" id="categories">1. Les catégories de problèmes</h2>
<p class="intro">{len(donnees["problemes"])} problèmes couvrant les agents de code, le RAG/données, les évaluations/red teaming et les SLM locaux, regroupés en quatre familles. Chaque carte mène au détail.</p>
<div class="quadrants">{"".join(cartes_quadrants)}</div>

<h2 class="partie" id="radar">2. Le radar (Axe 1 — Poste / Projets)</h2>
<p class="intro">Chaque point est un outil ou une pratique, placé dans la famille de son problème principal et dans l'anneau de son verdict côté poste, du centre (Adopter) vers l'extérieur (Écarter). Les outils hors périmètre poste n'y figurent pas (voir le tableau 3 axes pour leur statut Clients GC et Collègues). Survole un point pour son nom et son verdict Clients GC.</p>
<div class="legende-formes"><span>● plein : listes de veille</span><span>○ creux : ajouté par la veille ou le balayage</span><span>■ carré : fonction native ou plugin officiel Anthropic</span></div>
<div class="radar-bloc">{svg}{legende_radar(donnees, au_radar, numeros, quadrant_de)}</div>

<h2 class="partie" id="carte">3. Quels outils pour quels problèmes</h2>
<p class="intro">● problème principal de l'outil (couleur du verdict poste), ○ problème secondaire. Les filtres permettent d'isoler les recommandations Clients Grands Comptes, Collègues et les alertes sécurité/licences.</p>
{matrice(donnees, outils)}

<h2 class="partie" id="problemes">4. Problème par problème</h2>
<p class="intro">Pour chaque problème : constat issu des sources, état de l'art, contexte poste &amp; clients, et détail des outils avec leurs verdicts sur les 3 axes et alertes éventuelles.</p>
{sections}

<h2 class="partie" id="nouveautes">5. Ce que la veille a ajouté</h2>
<div class="nouveautes">
  <div class="carte"><h4>Problèmes non couverts par la liste initiale</h4><ul>{nouveaux_pb}</ul></div>
  <div class="carte"><h4>Études, radars et enquêtes</h4><ul>{sources}</ul></div>
</div>
<div class="carte" style="margin-top:16px"><h4>Ressources ajoutées, par problème</h4><ul>{"".join(nouvelles_ressources)}</ul></div>

<h2 class="partie" id="rapport">Rapport initial (2026-10-24)</h2>
<p class="intro">Le rapport de recherche initial avec ses 142 sources numérotées (les compléments ultérieurs et les contre-expertises multi-harnais sont dans <code>synthese/</code>).</p>
<article class="rapport">{rapport}</article>
</main>
</div>
<button class="theme" type="button">Clair / sombre</button>
<script>{JS}</script>
</body>
</html>"""
    sortie.write_text(page, encoding="utf-8", newline="\n")
    print(f"{sortie} : {len(page) // 1024} Ko, {len(numeros)} points au radar", file=sys.stderr)


if __name__ == "__main__":
    main()
