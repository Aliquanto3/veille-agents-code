"""Génère les capsules thématiques de veille (HTML compatible Gmail + Markdown) avec curseur d'état.

Usage :
  uv run --no-project python -I scripts/generer_capsules.py --statut
  uv run --no-project python -I scripts/generer_capsules.py --prochaine [--nb 1|2] [--check-gh]
  uv run --no-project python -I scripts/generer_capsules.py --numero 1 [--check-gh]
  uv run --no-project python -I scripts/generer_capsules.py --marquer-envoyee 1 [--mode envoi|brouillon]

Entrées :
  - synthese/capsules-plan.json (20 capsules couvrant 138/138 liens)
  - synthese/guide-liens.json (fiches détaillées neutralisées, zéro nom de client)

Sorties locales (hors git, dans contexte/) :
  - contexte/capsules-etat.json (curseur des capsules déjà envoyées / mises en brouillon)
  - contexte/capsules/<id>.html (HTML email 100 % styles inline compatible Gmail desktop & mobile)
  - contexte/capsules/<id>.md   (version Markdown de lecture rapide)
  - contexte/capsules/<id>.meta.json (objet compatible Windows CLI Gmail, chemins, deltas GitHub)
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

from urllib.parse import urlparse

RACINE = Path(__file__).resolve().parent.parent
PLAN_PATH = RACINE / "synthese" / "capsules-plan.json"
GUIDE_PATH = RACINE / "synthese" / "guide-liens.json"
ETAT_PATH = RACINE / "contexte" / "capsules-etat.json"
SORTIE_DIR = RACINE / "contexte" / "capsules"

# Couleurs monogrammes sobres par domaine / marque (100 % HTML/CSS inline compatible Gmail)
BRAND_STYLES: dict[str, tuple[str, str, str]] = {
    # (badge_text, bg_hex, fg_hex)
    "anthropic": ("AN", "#FBECE6", "#B34B26"),
    "microsoft": ("MS", "#E8F1FD", "#14499E"),
    "playwright": ("PW", "#E8F6EE", "#146347"),
    "github": ("GH", "#ECEEF2", "#141519"),
    "google": ("GO", "#EAF1FE", "#1A56C4"),
    "chrome": ("CR", "#EAF1FE", "#1A56C4"),
    "nvidia": ("NV", "#EEF6E4", "#477500"),
    "aws": ("AW", "#FEF3E2", "#9A4E00"),
    "openai": ("OA", "#E8F5F0", "#0E7459"),
    "mistral": ("MI", "#FEF0E4", "#B84A0E"),
    "meta": ("MT", "#E9F2FF", "#005BC4"),
    "cloudflare": ("CF", "#FEF0E4", "#B8530A"),
    "vercel": ("VC", "#ECEEF2", "#141519"),
    "cursor": ("CU", "#ECEEF2", "#141519"),
    "ibm": ("IB", "#E9F0FE", "#054ADA"),
    "ovh": ("OV", "#E8ECFA", "#000E9C"),
    "alibaba": ("AL", "#FEF0E4", "#B84C00"),
    "tencent": ("TC", "#E9F0FE", "#0046B8"),
    "linux-foundation": ("LF", "#E8EFF9", "#003778"),
    "langchain": ("LC", "#E7F2F2", "#1C3C3C"),
    "mlflow": ("ML", "#E6F4FC", "#016FA8"),
    "copilotkit": ("CK", "#EEF0FE", "#3B34C7"),
    "spotify": ("SP", "#E7F7EE", "#127A38"),
    "dolt": ("DL", "#E9EFFA", "#1E3A8A"),
    "gsap": ("GS", "#E9F8EE", "#0F6B2D"),
    "inr": ("NR", "#E7F6EC", "#156B34"),
    "semgrep": ("SG", "#E7F7EF", "#126E47"),
    "trivy": ("TV", "#EAEBFE", "#1904B5"),
    "snyk": ("SN", "#EFEFF6", "#444269"),
    "trufflehog": ("TH", "#FDF3E1", "#914E08"),
    "nuclei": ("NU", "#ECEEF2", "#141519"),
    "cisco": ("CS", "#E6F5FB", "#03729E"),
    "git": ("GT", "#FDECE8", "#B9371E"),
    "litellm": ("LL", "#FDF1EF", "#B83227"),
    "firecrawl": ("FC", "#FDEEE6", "#C23D00"),
    "apify": ("AP", "#E8F6EE", "#0D754A"),
    "huggingface": ("HF", "#FEF5E1", "#8E5E00"),
    "unsloth": ("US", "#E8F7F1", "#0D7554"),
    "heygen": ("HG", "#EFEDFE", "#4835CC"),
    "rust": ("RS", "#FBEDE6", "#9E350B"),
    "openspec": ("OS", "#E7F5F3", "#0F635D"),
    "serena": ("SR", "#EBF0FE", "#1D44B8"),
    "paperclip": ("PC", "#FDF1EF", "#B83227"),
    "arxiv": ("AX", "#FBEBEB", "#991717"),
    "medium": ("MD", "#ECEEF2", "#141519"),
}

DOMAIN_MONO_STYLES: dict[str, tuple[str, str]] = {
    "securite": ("#F5ECEB", "#7C241D"),
    "sdlc": ("#ECEFF6", "#1C3468"),
    "finops": ("#F5F0E4", "#6E440E"),
    "slm": ("#EAF2EE", "#174F3A"),
    "rag-front": ("#EFECE6", "#3E3A33"),
}


def charger_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def charger_etat() -> dict[str, Any]:
    if ETAT_PATH.exists():
        return charger_json(ETAT_PATH)
    return {"envoyees": [], "historique": []}


def sauver_etat(etat: dict[str, Any]) -> None:
    ETAT_PATH.parent.mkdir(parents=True, exist_ok=True)
    ETAT_PATH.write_text(json.dumps(etat, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def extraire_slug_github(url: str | None) -> str | None:
    if not url:
        return None
    m = re.match(r"https?://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", url)
    if not m:
        return None
    owner, repo = m.group(1), m.group(2).removesuffix(".git")
    return f"{owner}/{repo}"


def verifier_fraicheur_github(fiches_capsule: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Contrôle déterministe via gh api (zéro LLM) sur les dépôts GitHub de la capsule."""
    resultats: list[dict[str, Any]] = []
    for f in fiches_capsule:
        slug = extraire_slug_github(f.get("url"))
        if not slug:
            continue
        entree: dict[str, Any] = {"id": f["id"], "nom": f["nom"], "slug": slug, "statut": "ok", "notes": []}
        try:
            r = subprocess.run(
                ["gh", "api", f"repos/{slug}"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=12,
            )
            if r.returncode != 0:
                entree["statut"] = "indisponible"
                entree["notes"].append("API GitHub non accessible dans cet environnement")
                resultats.append(entree)
                continue
            repo_data = json.loads(r.stdout)
            pushed = (repo_data.get("pushed_at") or "")[:10]
            stars = repo_data.get("stargazers_count", 0)
            lic = (repo_data.get("license") or {}).get("spdx_id") or "inconnue"
            archived = bool(repo_data.get("archived"))
            entree["pushed_at"] = pushed
            entree["stars"] = stars
            entree["license_gh"] = lic
            entree["archived"] = archived

            if archived:
                entree["statut"] = "delta"
                entree["notes"].append("Dépôt archivé sur GitHub")

            lic_fiche = (f.get("conformite") or {}).get("licence", "")
            if lic not in ("inconnue", "NOASSERTION") and lic_fiche and lic.lower() not in lic_fiche.lower():
                entree["statut"] = "delta"
                entree["notes"].append(f"Licence GitHub ({lic}) différente de la fiche ({lic_fiche})")

            # Dernière release éventuelle
            rel = subprocess.run(
                ["gh", "api", f"repos/{slug}/releases/latest"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=10,
            )
            if rel.returncode == 0 and rel.stdout.strip():
                rel_data = json.loads(rel.stdout)
                tag = rel_data.get("tag_name") or ""
                pub = (rel_data.get("published_at") or "")[:10]
                if tag:
                    entree["latest_release"] = f"{tag} ({pub})"
                    entree["notes"].append(f"Dernière release : {tag} ({pub})")

            # Advisories de sécurité publiés sur le dépôt
            adv = subprocess.run(
                ["gh", "api", f"repos/{slug}/security-advisories?per_page=3"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=10,
            )
            if adv.returncode == 0 and adv.stdout.strip().startswith("["):
                adv_list = json.loads(adv.stdout)
                if adv_list:
                    latest_adv = adv_list[0]
                    ghsa = latest_adv.get("ghsa_id") or ""
                    sev = latest_adv.get("severity") or ""
                    pub_adv = (latest_adv.get("published_at") or "")[:10]
                    entree["statut"] = "delta"
                    entree["notes"].append(f"Advisory GitHub récent : {ghsa} ({sev}, {pub_adv})")

            if not entree["notes"]:
                entree["notes"].append(f"Dernier push {pushed} · {stars:,} étoiles · Licence {lic}".replace(",", " "))
        except FileNotFoundError:
            entree["statut"] = "indisponible"
            entree["notes"].append("CLI gh non trouvée dans le PATH")
        except Exception as exc:
            entree["statut"] = "indisponible"
            entree["notes"].append(f"Vérification interrompue : {str(exc)[:100]}")
        resultats.append(entree)
    return resultats


def md_inline_html(text: str, dark: bool = False) -> str:
    """Convertit le markdown léger (`code`, **gras**, *italique*) en HTML inline compatible Gmail."""
    out = html.escape(text or "")
    if dark:
        code_style = "font-family:Consolas,Menlo,monospace;font-size:12.5px;background:#262B38;padding:1px 5px;border-radius:4px;border:1px solid #3A4154;color:#F4F1EA;"
        strong_style = "color:#FFFFFF;"
    else:
        code_style = "font-family:Consolas,Menlo,monospace;font-size:12.5px;background:#F1EDE4;padding:1px 5px;border-radius:4px;border:1px solid #E2DDD2;color:#141519;"
        strong_style = "color:#141519;"
    out = re.sub(r"`([^`]+)`", f'<code style="{code_style}">\\1</code>', out)
    out = re.sub(r"\*\*(.+?)\*\*", f'<strong style="{strong_style}">\\1</strong>', out)
    out = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", out)
    return out


def nettoyer_objet_windows(objet: str) -> str:
    """Rend un objet Gmail sûr sous Windows cmd.exe (zéro %, \", &, |, <, > non protégés)."""
    s = objet.replace("%", " pourcent").replace('"', "'").replace("&", "et").replace("|", "-").replace("<", "").replace(">", "")
    return re.sub(r"\s+", " ", s).strip()


def style_verdict(verdict: str) -> tuple[str, str]:
    """Retourne (background, color) sobres WCAG AA pour un verdict."""
    if verdict in ("Adopter/Intégrer", "Déjà en place", "Intégrer"):
        return ("#E8F6F0", "#146347")
    if verdict in ("Tester", "S'inspirer"):
        return ("#EBF0FE", "#1D44B8")
    if verdict in ("À trancher", "Veille"):
        return ("#FDF3E1", "#914E08")
    if verdict == "Écarter":
        return ("#FDF1EF", "#B83227")
    return ("#F1EDE4", "#474B57")


# URLs PNG publiques fiables pour affichage des vrais logos dans Gmail
# (Gmail supprime les <svg> inline et les data: URI, mais affiche les <img src="https://..."> via son proxy)
LOGO_EMAIL_URLS: dict[str, str] = {
    "anthropic": "https://www.google.com/s2/favicons?domain=anthropic.com&sz=64",
    "microsoft": "https://www.google.com/s2/favicons?domain=microsoft.com&sz=64",
    "playwright": "https://www.google.com/s2/favicons?domain=playwright.dev&sz=64",
    "github": "https://github.com/github.png?size=64",
    "google": "https://www.google.com/s2/favicons?domain=google.com&sz=64",
    "chrome": "https://www.google.com/s2/favicons?domain=developer.chrome.com&sz=64",
    "nvidia": "https://www.google.com/s2/favicons?domain=nvidia.com&sz=64",
    "aws": "https://www.google.com/s2/favicons?domain=aws.amazon.com&sz=64",
    "openai": "https://www.google.com/s2/favicons?domain=openai.com&sz=64",
    "mistral": "https://www.google.com/s2/favicons?domain=mistral.ai&sz=64",
    "meta": "https://www.google.com/s2/favicons?domain=ai.meta.com&sz=64",
    "cloudflare": "https://www.google.com/s2/favicons?domain=cloudflare.com&sz=64",
    "vercel": "https://www.google.com/s2/favicons?domain=vercel.com&sz=64",
    "cursor": "https://www.google.com/s2/favicons?domain=cursor.com&sz=64",
    "ibm": "https://www.google.com/s2/favicons?domain=ibm.com&sz=64",
    "ovh": "https://www.google.com/s2/favicons?domain=ovhcloud.com&sz=64",
    "alibaba": "https://github.com/alibaba.png?size=64",
    "tencent": "https://github.com/TencentCloud.png?size=64",
    "linux-foundation": "https://github.com/agentgateway.png?size=64",
    "langchain": "https://www.google.com/s2/favicons?domain=langchain.com&sz=64",
    "mlflow": "https://www.google.com/s2/favicons?domain=mlflow.org&sz=64",
    "copilotkit": "https://github.com/CopilotKit.png?size=64",
    "spotify": "https://www.google.com/s2/favicons?domain=spotify.com&sz=64",
    "dolt": "https://github.com/dolthub.png?size=64",
    "gsap": "https://www.google.com/s2/favicons?domain=gsap.com&sz=64",
    "inr": "https://github.com/Institut-du-Numerique-Responsable.png?size=64",
    "semgrep": "https://www.google.com/s2/favicons?domain=semgrep.dev&sz=64",
    "trivy": "https://github.com/aquasecurity.png?size=64",
    "snyk": "https://www.google.com/s2/favicons?domain=snyk.io&sz=64",
    "trufflehog": "https://github.com/trufflesecurity.png?size=64",
    "nuclei": "https://github.com/projectdiscovery.png?size=64",
    "cisco": "https://www.google.com/s2/favicons?domain=cisco.com&sz=64",
    "git": "https://github.com/git-ai-project.png?size=64",
    "litellm": "https://github.com/BerriAI.png?size=64",
    "firecrawl": "https://github.com/firecrawl.png?size=64",
    "apify": "https://www.google.com/s2/favicons?domain=apify.com&sz=64",
    "huggingface": "https://github.com/OpenBMB.png?size=64",
    "unsloth": "https://www.google.com/s2/favicons?domain=unsloth.ai&sz=64",
    "heygen": "https://www.google.com/s2/favicons?domain=heygen.com&sz=64",
    "rust": "https://www.google.com/s2/favicons?domain=rust-lang.org&sz=64",
    "openspec": "https://github.com/Fission-AI.png?size=64",
    "serena": "https://github.com/oraios.png?size=64",
    "paperclip": "https://github.com/paperclipai.png?size=64",
    "arxiv": "https://www.google.com/s2/favicons?domain=arxiv.org&sz=64",
    "medium": "https://www.google.com/s2/favicons?domain=medium.com&sz=64",
}


def url_logo_email(f: dict[str, Any]) -> str | None:
    """Retourne une URL PNG HTTPS (64x64) affichable dans Gmail pour l'éditeur ou le dépôt."""
    lid = f.get("logo_id")
    if lid and lid in LOGO_EMAIL_URLS:
        return LOGO_EMAIL_URLS[lid]
    url = f.get("url") or ""
    slug = extraire_slug_github(url)
    if slug:
        owner = slug.split("/", 1)[0]
        return f"https://github.com/{owner}.png?size=64"
    if url.startswith("http"):
        host = urlparse(url).netloc.lower().removeprefix("www.")
        if host:
            return f"https://www.google.com/s2/favicons?domain={host}&sz=64"
    return None


def style_badge_outil(f: dict[str, Any]) -> tuple[str, str, str]:
    lid = f.get("logo_id")
    if lid and lid in BRAND_STYLES:
        return BRAND_STYLES[lid]
    bg, fg = DOMAIN_MONO_STYLES.get(f.get("domaine", "sdlc"), ("#F1EDE4", "#141519"))
    return (f.get("logo_mono") or "IA", bg, fg)


def libelle_portabilite(f: dict[str, Any]) -> str:
    cat = f.get("categorie_portabilite", "portable-standard")
    if cat == "hors-harnais":
        base = "Hors harnais (modèle, CI, lib ou méthode)"
    elif cat == "hooks-partiels":
        base = "Skills portables · hooks Claude seuls"
    elif cat == "restreint" or f.get("exception_harnais"):
        base = f"Restriction : {f.get('exception_harnais') or f.get('exception_cto') or 'limitée'}"
    else:
        base = "Portable 5 agents (SKILL.md / AGENTS.md / MCP)"
    exc_cto = f.get("exception_cto") or ""
    if "Copilot" in exc_cto and exc_cto not in base:
        base += f" · {exc_cto}"
    return base


def rendre_html_email(
    capsule: dict[str, Any],
    fiches: list[dict[str, Any]],
    total_capsules: int,
    deltas_gh: list[dict[str, Any]],
    date_jour: str,
) -> str:
    num = capsule["numero"]
    est_securite = num in (1, 2, 7, 8)
    accent_top = "#B83227" if est_securite else "#1D44B8"
    kicker_color = "#B83227" if est_securite else "#1D44B8"

    # Bloc fraîcheur GitHub optionnel (regroupé sobrement si tout est hors ligne)
    bloc_gh_html = ""
    if deltas_gh:
        tous_indispo = all(g["statut"] == "indisponible" for g in deltas_gh)
        if tous_indispo:
            bloc_gh_html = (
                '<tr><td style="padding:0 28px 20px 28px;">'
                '<div style="padding:10px 14px;background:#FAF8F4;border:1px solid #E2DDD2;border-radius:8px;'
                'font-family:\'Segoe UI\',Arial,sans-serif;font-size:12.5px;color:#474B57;">'
                f'<strong>Contrôle fraîcheur GitHub ({html.escape(date_jour)}) :</strong> non joignable hors ligne — fiches basées sur l’audit du {html.escape(date_jour)}.'
                '</div></td></tr>'
            )
        else:
            lignes_gh = []
            for g in deltas_gh:
                statut = g["statut"]
                if statut == "delta":
                    pill_bg, pill_fg, pill_txt = "#FDF1EF", "#B83227", "DELTA"
                elif statut == "indisponible":
                    pill_bg, pill_fg, pill_txt = "#FDF3E1", "#914E08", "HORS LIGNE"
                else:
                    pill_bg, pill_fg, pill_txt = "#E8F6F0", "#146347", "A JOUR"
                notes = " · ".join(g["notes"])
                lignes_gh.append(
                    f'<tr>'
                    f'<td style="padding:6px 0;border-top:1px solid #E2DDD2;font-family:\'Segoe UI\',Arial,sans-serif;font-size:12.5px;color:#141519;vertical-align:top;">'
                    f'<span style="display:inline-block;padding:1px 6px;border-radius:4px;background:{pill_bg};color:{pill_fg};font-weight:700;font-size:10.5px;letter-spacing:0.04em;margin-right:6px;">{pill_txt}</span>'
                    f'<strong>{html.escape(g["slug"])}</strong> — <span style="color:#474B57;">{html.escape(notes)}</span>'
                    f'</td></tr>'
                )
            bloc_gh_html = (
                '<tr><td style="padding:0 28px 20px 28px;">'
                '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
                'style="background:#FAF8F4;border:1px solid #E2DDD2;border-radius:8px;">'
                '<tr><td style="padding:14px 16px;">'
                f'<div style="font-family:\'Segoe UI\',Arial,sans-serif;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:0.1em;color:#474B57;margin-bottom:8px;">Contrôle fraîcheur GitHub ({html.escape(date_jour)})</div>'
                '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">'
                + "".join(lignes_gh)
                + '</table></td></tr></table></td></tr>'
            )

    # Cartes outils (tables inline compatibles Gmail)
    cartes_html = []
    for idx, f in enumerate(fiches):
        badge_txt, badge_bg, badge_fg = style_badge_outil(f)
        logo_url = url_logo_email(f)
        if logo_url:
            badge_cell_html = (
                f'<table role="presentation" width="36" height="36" cellpadding="0" cellspacing="0" border="0" '
                f'style="background:#FFFFFF;border:1px solid #E2DDD2;border-radius:7px;">'
                f'<tr><td align="center" valign="middle" style="padding:3px;">'
                f'<img src="{html.escape(logo_url)}" width="28" height="28" alt="{html.escape(badge_txt)}" '
                f'style="display:block;width:28px;height:28px;border:0;border-radius:4px;font-family:Georgia,serif;font-weight:700;font-size:11px;color:{badge_fg};">'
                f'</td></tr></table>'
            )
        else:
            badge_cell_html = (
                f'<table role="presentation" width="36" height="36" cellpadding="0" cellspacing="0" border="0" '
                f'style="background:{badge_bg};border:1px solid #E2DDD2;border-radius:7px;">'
                f'<tr><td align="center" valign="middle" style="font-family:Georgia,serif;font-weight:700;font-size:11.5px;color:{badge_fg};letter-spacing:0.03em;">{html.escape(badge_txt)}</td></tr>'
                f'</table>'
            )
        cto_bg, cto_fg = style_verdict(f["axes"]["clients_gc"])
        perso_bg, perso_fg = style_verdict(f["axes"]["perso_projets"])
        vendor = f.get("logo_vendor") or (f["vagues"][0] if f.get("vagues") else "Veille")
        licence = (f.get("conformite") or {}).get("licence", "n/c")
        url = f.get("url") or ""
        lien_nom = (
            f'<a href="{html.escape(url)}" style="color:#141519;text-decoration:none;border-bottom:1px solid #CBC4B5;">{html.escape(f["nom"])}</a>'
            if url
            else html.escape(f["nom"])
        )

        alerte_bloc = ""
        if f.get("alerte"):
            est_bloquant = f["conformite"].get("risque") == "bloquant" or bool(f.get("urgence_si")) or f["axes"]["clients_gc"] == "Écarter"
            al_bg = "#FDF1EF" if est_bloquant else "#FDF3E1"
            al_bd = "#F1CBC6" if est_bloquant else "#F0D8A8"
            al_fg = "#B83227" if est_bloquant else "#914E08"
            al_lbl = "Alerte critique" if est_bloquant else "Vigilance déploiement"
            alerte_bloc = (
                f'<div style="margin-top:10px;padding:9px 12px;background:{al_bg};border:1px solid {al_bd};border-radius:6px;'
                f'font-family:\'Segoe UI\',Arial,sans-serif;font-size:13px;line-height:1.48;color:{al_fg};">'
                f'<strong>{al_lbl} ({html.escape(licence)}) :</strong> {md_inline_html(f["alerte"])}</div>'
            )

        diff_bloc = ""
        if f.get("ecart_claude") == "rouge":
            diff_bloc = (
                f'<div style="margin-top:9px;padding:8px 12px;background:#EBF0FE;border-radius:6px;'
                f'font-family:\'Segoe UI\',Arial,sans-serif;font-size:12.5px;line-height:1.48;color:#1D44B8;">'
                f'<strong>Révisé vs veille Claude Code :</strong> <span style="color:#141519;">{md_inline_html(f["correction_claude"])}</span></div>'
            )

        projets_str = ""
        if f.get("projets_cibles"):
            tags = " ".join(
                f'<span style="display:inline-block;font-family:Consolas,Menlo,monospace;font-size:11.5px;background:#F1EDE4;border:1px solid #E2DDD2;border-radius:4px;padding:1px 6px;color:#474B57;margin-right:4px;">{html.escape(p)}</span>'
                for p in f["projets_cibles"]
            )
            projets_str = f'<div style="margin-top:6px;">{tags}</div>'

        sep_top = "border-top:1px solid #E2DDD2;padding-top:18px;margin-top:18px;" if idx > 0 else ""

        cartes_html.append(
            f'<div style="{sep_top}">'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">'
            f'<tr>'
            f'<td width="40" valign="top" style="padding-right:12px;">'
            f'{badge_cell_html}'
            f'</td>'
            f'<td valign="top">'
            f'<div style="font-family:\'Segoe UI\',Arial,sans-serif;font-size:15.5px;font-weight:700;line-height:1.28;color:#141519;">{lien_nom}</div>'
            f'<div style="font-family:\'Segoe UI\',Arial,sans-serif;font-size:12px;color:#6B6F7B;margin-top:2px;">'
            f'{html.escape(vendor)} · Licence {html.escape(licence)} · {html.escape(libelle_portabilite(f))}'
            f'</div>'
            f'<div style="margin-top:8px;">'
            f'<span style="display:inline-block;padding:2px 8px;border-radius:999px;background:{cto_bg};color:{cto_fg};font-family:\'Segoe UI\',Arial,sans-serif;font-size:11.5px;font-weight:700;margin-right:6px;">CTO : {html.escape(f["axes"]["clients_gc"])}</span>'
            f'<span style="display:inline-block;padding:2px 8px;border-radius:999px;background:{perso_bg};color:{perso_fg};font-family:\'Segoe UI\',Arial,sans-serif;font-size:11.5px;font-weight:700;">Poste : {html.escape(f["axes"]["perso_projets"])}</span>'
            f'</div>'
            f'<div style="margin-top:9px;font-family:\'Segoe UI\',Arial,sans-serif;font-size:14px;line-height:1.52;color:#141519;">{md_inline_html(f["resume_court"])}</div>'
            f'<div style="margin-top:7px;font-family:\'Segoe UI\',Arial,sans-serif;font-size:13.3px;line-height:1.52;color:#474B57;">'
            f'<strong style="color:#141519;">Pour toi :</strong> {md_inline_html(f["en_pratique_perso"])}'
            f'</div>'
            f'{projets_str}'
            f'{alerte_bloc}'
            f'{diff_bloc}'
            f'</td>'
            f'</tr>'
            f'</table>'
            f'</div>'
        )

    projets_badges = " ".join(
        f'<span style="display:inline-block;font-family:Consolas,Menlo,monospace;font-size:12px;background:#232732;border:1px solid #3A4154;border-radius:4px;padding:2px 8px;color:#F4F1EA;margin-right:6px;">{html.escape(p)}</span>'
        for p in capsule["projets_locaux"]
    )

    ap = capsule.get("action_prompt") or {}
    prompt_bloc_html = ""
    if ap.get("prompt"):
        dossier_txt = html.escape(ap.get("dossier", ""))
        agent_txt = html.escape(ap.get("agent", ""))
        prompt_txt = html.escape(ap["prompt"])
        meta_bits = []
        if dossier_txt:
            meta_bits.append(f'<strong style="color:#FFFFFF;">Dossier :</strong> <code style="font-family:Consolas,Menlo,monospace;font-size:12px;background:#262B38;padding:1px 6px;border-radius:4px;border:1px solid #3A4154;color:#F4F1EA;">{dossier_txt}</code>')
        if agent_txt:
            meta_bits.append(f'<strong style="color:#FFFFFF;">Agent :</strong> <span style="color:#D8D5CD;">{agent_txt}</span>')
        meta_line = " &nbsp;·&nbsp; ".join(meta_bits)
        prompt_bloc_html = (
            '<div style="margin:14px 0 14px 0;padding:12px 14px;background:#0F1117;border:1px solid #353C4E;border-radius:7px;">'
            '<div style="font-family:\'Segoe UI\',Arial,sans-serif;font-size:10.5px;font-weight:700;text-transform:uppercase;letter-spacing:0.1em;color:#93C5FD;margin-bottom:6px;">Prompt prêt à copier dans un agent</div>'
            f'<div style="font-family:\'Segoe UI\',Arial,sans-serif;font-size:12px;line-height:1.5;color:#C8C5BC;margin-bottom:9px;">{meta_line}</div>'
            f'<div style="font-family:Consolas,Menlo,monospace;font-size:12.5px;line-height:1.56;color:#F4F1EA;white-space:pre-wrap;user-select:all;">{prompt_txt}</div>'
            '</div>'
        )

    progress_pct = round((num / total_capsules) * 100)

    return f"""<!doctype html>
<html lang="fr">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:#F6F3EC;color:#141519;-webkit-font-smoothing:antialiased;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#F6F3EC;padding:22px 12px;">
  <tr>
    <td align="center">
      <table role="presentation" width="640" cellpadding="0" cellspacing="0" border="0" style="width:100%;max-width:640px;background:#FFFFFF;border:1px solid #E2DDD2;border-top:3.5px solid {accent_top};border-radius:10px;overflow:hidden;">

        <!-- En-tête éditorial -->
        <tr>
          <td style="padding:24px 28px 18px 28px;border-bottom:1px solid #E2DDD2;">
            <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
              <tr>
                <td style="padding-right:12px;font-family:'Segoe UI',Arial,sans-serif;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:0.12em;color:{kicker_color};">
                  Capsule {num:02d} / {total_capsules} · Semaine {capsule['semaine']} · {html.escape(capsule['duree'])} de lecture
                </td>
                <td align="right" style="white-space:nowrap;font-family:Consolas,Menlo,monospace;font-size:11px;color:#6B6F7B;">
                  {progress_pct}&nbsp;% du parcours
                </td>
              </tr>
            </table>
            <h1 style="margin:10px 0 8px 0;font-family:Georgia,'Times New Roman',serif;font-size:26px;font-weight:400;line-height:1.18;letter-spacing:-0.02em;color:#141519;">
              {html.escape(capsule['titre'])}
            </h1>
            <p style="margin:0 0 12px 0;font-family:'Segoe UI',Arial,sans-serif;font-size:14.5px;line-height:1.5;color:#474B57;">
              {html.escape(capsule['sous_titre'])}
            </p>
            <p style="margin:0;padding:11px 14px;background:#FAF8F4;border-left:2px solid #141519;font-family:'Segoe UI',Arial,sans-serif;font-size:13.8px;line-height:1.52;color:#141519;">
              {md_inline_html(capsule['enjeu'])}
            </p>
          </td>
        </tr>

        <!-- Liste des outils de la capsule -->
        <tr>
          <td style="padding:20px 28px 22px 28px;">
            <div style="font-family:'Segoe UI',Arial,sans-serif;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:0.11em;color:#6B6F7B;margin-bottom:14px;">
              {len(fiches)} ressources clés de cette capsule
            </div>
            {"".join(cartes_html)}
          </td>
        </tr>

        <!-- Contrôle fraîcheur GitHub (si activé) -->
        {bloc_gh_html}

        <!-- Bloc action concrète (contraste éditorial sombre) -->
        <tr>
          <td style="padding:0 28px 24px 28px;">
            <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#181B22;border-radius:8px;color:#F4F1EA;">
              <tr>
                <td style="padding:18px 20px;">
                  <div style="font-family:'Segoe UI',Arial,sans-serif;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:0.11em;color:#F29B8E;margin-bottom:8px;">
                    Micro-action recommandée (10–15 min)
                  </div>
                  <div style="font-family:'Segoe UI',Arial,sans-serif;font-size:14px;line-height:1.55;color:#F4F1EA;margin-bottom:10px;">
                    {md_inline_html(capsule['micro_action'], dark=True)}
                  </div>
                  <div style="margin-bottom:6px;">{projets_badges}</div>
                  {prompt_bloc_html}
                  <div style="padding-top:12px;border-top:1px solid #2E3340;font-family:'Segoe UI',Arial,sans-serif;font-size:13px;line-height:1.52;color:#C8C5BC;">
                    <strong style="color:#FFFFFF;">Angle clients / collègues :</strong> {md_inline_html(capsule['angle_client_collegues'], dark=True)}
                  </div>
                </td>
              </tr>
            </table>
          </td>
        </tr>

        <!-- Pied de page -->
        <tr>
          <td style="padding:14px 28px 20px 28px;background:#FAF8F4;border-top:1px solid #E2DDD2;font-family:'Segoe UI',Arial,sans-serif;font-size:12px;line-height:1.5;color:#6B6F7B;">
            Généré localement depuis <code style="font-family:Consolas,Menlo,monospace;font-size:11.5px;">veille-agents-code</code> le {html.escape(date_jour)} · Aucune donnée confidentielle client incluse · Référence complète dans <code style="font-family:Consolas,Menlo,monospace;font-size:11.5px;">synthese/guide-pedagogique-liens.html</code>.
          </td>
        </tr>

      </table>
    </td>
  </tr>
</table>
</body>
</html>"""


def rendre_markdown(
    capsule: dict[str, Any],
    fiches: list[dict[str, Any]],
    total_capsules: int,
    deltas_gh: list[dict[str, Any]],
    date_jour: str,
) -> str:
    lignes = [
        f"# Capsule {capsule['numero']:02d}/{total_capsules} — {capsule['titre']}",
        f"*Semaine {capsule['semaine']} · {capsule['duree']} de lecture · Générée le {date_jour}*",
        "",
        f"> {capsule['enjeu']}",
        "",
        "## Ressources de la capsule",
        "",
    ]
    for f in fiches:
        url = f.get("url") or ""
        titre = f"[{f['nom']}]({url})" if url else f["nom"]
        lic = (f.get("conformite") or {}).get("licence", "n/c")
        lignes.append(f"### {titre}")
        lignes.append(
            f"- **Verdicts** : CTO = `{f['axes']['clients_gc']}` · Poste = `{f['axes']['perso_projets']}` · Collègues = `{f['axes']['collegues']}`"
        )
        lignes.append(f"- **Licence & portabilité** : `{lic}` · {libelle_portabilite(f)}")
        lignes.append(f"- **Rôle** : {f['resume_court']}")
        lignes.append(f"- **Pour toi** : {f['en_pratique_perso']}")
        if f.get("alerte"):
            lignes.append(f"- **Alerte / vigilance** : {f['alerte']}")
        if f.get("ecart_claude") == "rouge":
            lignes.append(f"- **Révisé vs Claude Code** : {f['correction_claude']}")
        lignes.append("")

    if deltas_gh:
        lignes.append(f"## Contrôle fraîcheur GitHub ({date_jour})")
        for g in deltas_gh:
            lignes.append(f"- **[{g['statut'].upper()}] `{g['slug']}`** : {' · '.join(g['notes'])}")
        lignes.append("")

    lignes.extend(
        [
            "## Micro-action (10–15 min)",
            capsule["micro_action"],
            "",
            f"**Dépôts locaux concernés** : {', '.join(f'`{p}`' for p in capsule['projets_locaux'])}",
            "",
        ]
    )
    ap = capsule.get("action_prompt") or {}
    if ap.get("prompt"):
        lignes.extend(
            [
                "### Prompt prêt à copier",
                f"- **Dossier** : `{ap.get('dossier', '')}`",
                f"- **Agent conseillé** : {ap.get('agent', '')}",
                "",
                "```text",
                ap["prompt"],
                "```",
                "",
            ]
        )
    lignes.extend(
        [
            "## Angle clients & collègues",
            capsule["angle_client_collegues"],
            "",
        ]
    )
    return "\n".join(lignes)


def afficher_statut(plan: dict[str, Any], etat: dict[str, Any]) -> None:
    envoyees = set(etat.get("envoyees", []))
    total = len(plan["capsules"])
    print(f"Progression : {len(envoyees)} / {total} capsules traitées")
    restantes = [c for c in plan["capsules"] if c["numero"] not in envoyees]
    if restantes:
        print(f"Prochaine capsule : C{restantes[0]['numero']:02d} — {restantes[0]['titre']}")
    else:
        print("Parcours terminé (20/20). Utilisez --reinitialiser pour repartir au début.")
    print("")
    for c in plan["capsules"]:
        marque = "[FAIT]" if c["numero"] in envoyees else "[    ]"
        print(f"  {marque} C{c['numero']:02d} (S{c['semaine']}, {len(c['outils'])} liens, {c['duree']}) — {c['titre']}")


def main() -> None:
    reconf = getattr(sys.stdout, "reconfigure", None)
    if reconf:
        reconf(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Générateur de capsules de veille compatibles Gmail.")
    parser.add_argument("--statut", action="store_true", help="Afficher la progression et les 20 capsules.")
    parser.add_argument("--prochaine", action="store_true", help="Générer la ou les prochaines capsules non envoyées.")
    parser.add_argument("--nb", type=int, default=1, help="Nombre de capsules à générer avec --prochaine (ex. 1 ou 2).")
    parser.add_argument("--numero", type=int, nargs="+", help="Générer une ou plusieurs capsules précises par numéro (1-20).")
    parser.add_argument("--check-gh", action="store_true", help="Contrôler la fraîcheur GitHub (releases, licences, advisories) via gh api.")
    parser.add_argument("--marquer-envoyee", type=int, nargs="+", help="Marquer ces numéros de capsules comme envoyés dans le curseur.")
    parser.add_argument("--mode", choices=["envoi", "brouillon"], default="envoi", help="Mode enregistré avec --marquer-envoyee.")
    parser.add_argument("--reinitialiser", action="store_true", help="Réinitialiser le curseur local.")
    args = parser.parse_args()

    plan = charger_json(PLAN_PATH)
    guide = charger_json(GUIDE_PATH)
    by_id = {f["id"]: f for f in guide["fiches"]}
    etat = charger_etat()
    date_jour = dt.date.today().isoformat()

    if args.reinitialiser:
        sauver_etat({"envoyees": [], "historique": []})
        print("Curseur réinitialisé (0/20).")
        return

    if args.marquer_envoyee:
        envoyees = set(etat.get("envoyees", []))
        hist = list(etat.get("historique", []))
        for n in args.marquer_envoyee:
            envoyees.add(n)
            hist.append({"numero": n, "date": dt.datetime.now().isoformat(timespec="seconds"), "mode": args.mode})
        etat["envoyees"] = sorted(envoyees)
        etat["historique"] = hist
        sauver_etat(etat)
        print(f"Curseur mis à jour : {len(envoyees)}/{len(plan['capsules'])} capsules marquées ({args.mode}).")
        return

    if args.statut or (not args.prochaine and not args.numero):
        afficher_statut(plan, etat)
        return

    envoyees = set(etat.get("envoyees", []))
    cibles: list[dict[str, Any]] = []
    if args.numero:
        par_num = {c["numero"]: c for c in plan["capsules"]}
        for n in args.numero:
            if n not in par_num:
                raise SystemExit(f"Capsule numéro {n} inexistante (1..{len(plan['capsules'])}).")
            cibles.append(par_num[n])
    else:
        restantes = [c for c in plan["capsules"] if c["numero"] not in envoyees]
        if not restantes:
            print("Toutes les 20 capsules ont déjà été traitées.")
            return
        cibles = restantes[: max(1, args.nb)]

    SORTIE_DIR.mkdir(parents=True, exist_ok=True)
    sorties = []
    for cap in cibles:
        fiches_cap = [by_id[oid] for oid in cap["outils"]]
        deltas = verifier_fraicheur_github(fiches_cap) if args.check_gh else []
        html_doc = rendre_html_email(cap, fiches_cap, len(plan["capsules"]), deltas, date_jour)
        md_doc = rendre_markdown(cap, fiches_cap, len(plan["capsules"]), deltas, date_jour)

        html_path = SORTIE_DIR / f"{cap['id']}.html"
        md_path = SORTIE_DIR / f"{cap['id']}.md"
        meta_path = SORTIE_DIR / f"{cap['id']}.meta.json"

        html_path.write_text(html_doc, encoding="utf-8")
        md_path.write_text(md_doc, encoding="utf-8")

        objet_brut = f"[Veille IA {cap['numero']:02d}/{len(plan['capsules'])}] {cap['titre']}"
        meta = {
            "numero": cap["numero"],
            "id": cap["id"],
            "semaine": cap["semaine"],
            "duree": cap["duree"],
            "objet": nettoyer_objet_windows(objet_brut),
            "html_path": str(html_path),
            "md_path": str(md_path),
            "nb_outils": len(fiches_cap),
            "nb_deltas_gh": sum(1 for g in deltas if g["statut"] == "delta"),
            "deltas_gh": deltas,
            "date": date_jour,
        }
        meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        sorties.append(meta)

    print(json.dumps({"generees": sorties}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
