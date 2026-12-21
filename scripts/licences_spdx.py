"""Expressions SPDX du champ `conformite.spdx` (méthode §9.3) : validation et licence la plus restrictive.

Module partagé par `audit_fraicheur.py` (validation) et `generer_html.py` (badge). Hors ligne, sans dépendance.

Grammaire acceptée (sous-ensemble de SPDX 2.3) : identifiants de la liste fermée `LICENCES` ou `LicenseRef-<nom>`,
reliés par `AND`, `OR`, `WITH <exception>` (exception de la liste `EXCEPTIONS`) et parenthèses. `NOASSERTION` et
`NONE` ne valent que seuls.
"""

from __future__ import annotations

import re

SPDX_SPECIAUX = {
    "LicenseRef-proprietaire": "Licence propriétaire : service fermé, fonction native ou composant non libre",
    "NOASSERTION": "Licence inconnue ou non déclarée",
    "NONE": "Aucune licence : tous droits réservés",
}

# Rang de restriction, du plus permissif au plus restrictif. Le badge prend la couleur du rang.
PERMISSIVE, COPYLEFT_FAIBLE, COPYLEFT_FORT, INCONNUE, RESTRICTIVE = range(5)
CLASSE_RANG = {
    PERMISSIVE: ("permissive", "permissive"),
    COPYLEFT_FAIBLE: ("copyleft-faible", "copyleft faible (fichier ou bibliothèque)"),
    COPYLEFT_FORT: ("copyleft-fort", "copyleft fort"),
    INCONNUE: ("inconnue", "inconnue"),
    RESTRICTIVE: ("restrictive", "restrictive : copyleft réseau, non OSI, propriétaire ou aucune licence"),
}

# Liste fermée versionnée (2026-12-21, OFL-1.1 ajoutée) : SPDX présents dans le bilan et licences courantes.
# Un vrai identifiant SPDX absent d'ici s'ajoute ici, avec son rang (https://spdx.org/licenses/).
LICENCES = {
    **dict.fromkeys(
        ["0BSD", "Apache-2.0", "Artistic-2.0", "BSD-2-Clause", "BSD-3-Clause", "BSL-1.0", "CC-BY-3.0", "CC-BY-4.0",
         "CC0-1.0", "ISC", "MIT", "MIT-0", "PSF-2.0", "Python-2.0", "Unlicense", "UPL-1.0", "Zlib"],
        PERMISSIVE,
    ),
    **dict.fromkeys(
        ["CC-BY-SA-4.0", "EPL-2.0", "LGPL-2.1-only", "LGPL-2.1-or-later", "LGPL-3.0-only", "LGPL-3.0-or-later",
         "MPL-2.0", "OFL-1.1"],
        COPYLEFT_FAIBLE,
    ),
    **dict.fromkeys(
        ["EUPL-1.2", "GPL-2.0-only", "GPL-2.0-or-later", "GPL-3.0-only", "GPL-3.0-or-later"], COPYLEFT_FORT
    ),
    **dict.fromkeys(
        ["AGPL-3.0-only", "AGPL-3.0-or-later", "BUSL-1.1", "CC-BY-NC-4.0", "CC-BY-NC-ND-4.0", "CC-BY-NC-SA-4.0",
         "CC-BY-ND-4.0", "CreativeML-OpenRAIL-M", "Elastic-2.0", "PolyForm-Noncommercial-1.0.0",
         "PolyForm-Small-Business-1.0.0", "SSPL-1.0"],
        RESTRICTIVE,
    ),
    "NOASSERTION": INCONNUE,
    "NONE": RESTRICTIVE,
}
EXCEPTIONS = {"Classpath-exception-2.0", "GCC-exception-3.1", "LLVM-exception"}
OPERATEURS = {"AND", "OR", "WITH"}
MOTIF_JETON = re.compile(r"\s*(\(|\)|[A-Za-z0-9.+-]+)")
MOTIF_LICENSEREF = re.compile(r"^LicenseRef-[A-Za-z0-9.-]+$")


class ErreurSpdx(ValueError):
    """Expression SPDX invalide ; le message dit quoi corriger."""


def _jetons(expr: str) -> list[str]:
    jetons, pos = [], 0
    while pos < len(expr):
        m = MOTIF_JETON.match(expr, pos)
        if not m:
            if expr[pos:].strip():
                raise ErreurSpdx(f"caractère inattendu « {expr[pos:].strip()[0]} »")
            break
        jetons.append(m.group(1))
        pos = m.end()
    return jetons


def _rang_id(ident: str) -> int:
    if ident in LICENCES:
        return LICENCES[ident]
    if MOTIF_LICENSEREF.match(ident):
        return RESTRICTIVE  # LicenseRef-* : licence non OSI propre à l'outil, ou propriétaire
    raise ErreurSpdx(
        f"identifiant inconnu « {ident} » (vrai identifiant SPDX : l'ajouter à LICENCES de scripts/licences_spdx.py ; "
        "sinon LicenseRef-<nom>, NOASSERTION ou NONE)"
    )


def analyser(expr: object) -> tuple[int, str, list[str]]:
    """Valide l'expression ; renvoie (rang le plus restrictif applicable, identifiant décisif, identifiants).

    `AND` retient la plus restrictive des deux parties, `OR` la plus permissive (le choix appartient à
    l'utilisateur), `WITH` garde le rang de la licence (l'exception n'élargit pas le badge).
    """
    if not isinstance(expr, str) or not expr.strip():
        raise ErreurSpdx("absent")
    jetons = _jetons(expr)
    idents: list[str] = []
    i = 0

    def lire_atome() -> tuple[int, str]:
        nonlocal i
        if i >= len(jetons):
            raise ErreurSpdx("expression tronquée")
        j = jetons[i]
        i += 1
        if j == "(":
            res = lire_ou()
            if i >= len(jetons) or jetons[i] != ")":
                raise ErreurSpdx("parenthèse non fermée")
            i += 1
            return res
        if j in OPERATEURS or j == ")":
            raise ErreurSpdx(f"opérateur ou parenthèse inattendu « {j} »")
        idents.append(j)
        rang = _rang_id(j)
        if i < len(jetons) and jetons[i] == "WITH":
            i += 1
            if i >= len(jetons) or jetons[i] not in EXCEPTIONS:
                exc = jetons[i] if i < len(jetons) else ""
                raise ErreurSpdx(f"exception inconnue « {exc} » après WITH (liste EXCEPTIONS de scripts/licences_spdx.py)")
            i += 1
        return rang, j

    def lire_et() -> tuple[int, str]:
        nonlocal i
        res = lire_atome()
        while i < len(jetons) and jetons[i] == "AND":
            i += 1
            res = max(res, lire_atome(), key=lambda r: r[0])
        return res

    def lire_ou() -> tuple[int, str]:
        nonlocal i
        res = lire_et()
        while i < len(jetons) and jetons[i] == "OR":
            i += 1
            res = min(res, lire_et(), key=lambda r: r[0])
        return res

    rang, decisif = lire_ou()
    if i != len(jetons):
        raise ErreurSpdx(f"jeton en trop « {jetons[i]} » (opérateurs admis : AND, OR, WITH, en majuscules)")
    if len(idents) > 1 and {"NOASSERTION", "NONE"} & set(idents):
        raise ErreurSpdx("NOASSERTION et NONE ne valent que seuls")
    return rang, decisif, idents


def erreur_spdx(expr: object) -> str | None:
    """Message d'erreur si l'expression est absente ou invalide, sinon None."""
    try:
        analyser(expr)
    except ErreurSpdx as exc:
        return str(exc) if str(exc) == "absent" else f"invalide « {expr} » : {exc}"
    return None


# Termes d'une licence non permissive dans le texte libre `conformite.licence`.
MOTIF_TEXTE_RESTRICTIF = re.compile(
    r"AGPL|\bGPL|SSPL|Server Side Public|BUSL|Business Source|Elastic License|ELv2|PolyForm|\bNC\b|BY-NC|"
    r"non[\s-]?commerci|non.OSI|propri[ée]taire|Commons Clause|"
    r"\bRider\b|OpenRAIL|Community License|\bcustom\b|\baucune\b",
    re.IGNORECASE,
)
