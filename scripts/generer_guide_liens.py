"""Génère la page HTML éditoriale de synthèse décisionnelle des liens de veille (v3).

Usage :
  uv run --no-project python -I scripts/generer_guide_liens.py [sortie.html]

Entrée : synthese/guide-liens.json (142 fiches au 2026-12-20, couvrant 100 % des liens sources/*.txt + ajouts clés).
Sortie : synthese/guide-pedagogique-liens.html — page HTML autonome (100 % hors ligne, zéro requête externe) :
  - Direction artistique éditoriale suisse (papier chaud, serif display + sans UI, palette fermée 3 accents, zéro emoji icône) ;
  - 45 logos éditeurs/outils vectoriels SVG intégrés hors ligne + monogrammes éditoriaux cohérents ;
  - Bandeau exécutif Bento non replié : 5 risques critiques SI à auditer immédiatement + pièges licences UE/non-OSI + portabilité honnête & GitHub Copilot ;
  - Bascule « Synthèse exécutive CTO (Top 29) » / « Registre complet (138) » + 3 vues (CTO · Poste & Projets · Formation Collègues) ;
  - Descriptions complètes sur 1–2 lignes sans aucune troncature « … » au milieu d'une phrase ;
  - Palette de commandes Ctrl+K / ⌘K, barre de progression de lecture, count-up tabulaire, tiroir <dialog> avec bouton Copier ;
  - 6 garde-fous : prefers-reduced-motion, WCAG AA >= 4,5:1, animations transform/opacity uniquement, mobile-first, single-file, focus clavier visible.
"""

import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
ENTREE_DEFAUT = RACINE / "synthese" / "guide-liens.json"
SORTIE_DEFAUT = RACINE / "synthese" / "guide-pedagogique-liens.html"

# Bibliothèque de 45 logos SVG vectoriels autonomes (viewBox 0 0 24 24, 100 % hors ligne)
LOGOS_SVG: dict[str, str] = {
    "anthropic": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<path d="M13.9 5h2.7L21 19h-2.8l-1-3h-4.4l1.1-2.5h2.5L15.1 9l-1.2-4zM8.2 5h2.8l4.5 14h-2.8l-.9-3H7.2l-.9 3H3.5L8.2 5zm.1 8.5h2.6L9.6 9.1 8.3 13.5z" fill="#D97757"/>'
        "</svg>"
    ),
    "microsoft": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<rect x="3" y="3" width="8.5" height="8.5" rx="1" fill="#F25022"/>'
        '<rect x="12.5" y="3" width="8.5" height="8.5" rx="1" fill="#7FBA00"/>'
        '<rect x="3" y="12.5" width="8.5" height="8.5" rx="1" fill="#00A4EF"/>'
        '<rect x="12.5" y="12.5" width="8.5" height="8.5" rx="1" fill="#FFB900"/>'
        "</svg>"
    ),
    "playwright": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<path d="M4 6.5c3-1.2 6.5-.8 9 .8-.4 4.8-2.4 8.5-5.8 9.2-2.2-.8-3.4-4.7-3.2-10z" fill="#E2574C"/>'
        '<path d="M11 8.2c3-1.4 6.7-1 9.2.7-.3 5.2-2.4 9.2-6 10-2.5-.9-3.6-5-3.2-10.7z" fill="#2EAD33"/>'
        '<circle cx="14.2" cy="12.2" r="1.1" fill="#fff"/><circle cx="17.6" cy="12.7" r="1.1" fill="#fff"/>'
        '<path d="M13.8 15.3c1.2 1.1 2.7 1.1 3.9.2" stroke="#fff" stroke-width="1.3" stroke-linecap="round" fill="none"/>'
        "</svg>"
    ),
    "github": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<path fill="#181717" d="M12 2C6.48 2 2 6.58 2 12.24c0 4.52 2.87 8.36 6.84 9.72.5.09.68-.22.68-.49 0-.24-.01-.88-.01-1.72-2.78.62-3.37-1.37-3.37-1.37-.45-1.18-1.11-1.49-1.11-1.49-.91-.64.07-.63.07-.63 1 .07 1.53 1.05 1.53 1.05.9 1.57 2.35 1.12 2.92.85.09-.66.35-1.12.64-1.38-2.22-.26-4.56-1.14-4.56-5.06 0-1.12.39-2.03 1.03-2.75-.1-.26-.45-1.3.1-2.71 0 0 .84-.27 2.75 1.05A9.3 9.3 0 0 1 12 6.84c.85 0 1.71.12 2.51.35 1.91-1.32 2.75-1.05 2.75-1.05.55 1.41.2 2.45.1 2.71.64.72 1.03 1.63 1.03 2.75 0 3.93-2.34 4.8-4.57 5.05.36.32.68.94.68 1.9 0 1.37-.01 2.48-.01 2.82 0 .27.18.59.69.49A10.22 10.22 0 0 0 22 12.24C22 6.58 17.52 2 12 2z"/>'
        "</svg>"
    ),
    "google": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<path fill="#EA4335" d="M12 5.2c1.8 0 3.4.6 4.6 1.8l2.6-2.6C17.4 2.7 14.9 1.8 12 1.8 8 1.8 4.6 4.1 2.9 7.4l3.1 2.4C6.8 7.1 9.2 5.2 12 5.2z"/>'
        '<path fill="#4285F4" d="M21.8 12.2c0-.7-.1-1.4-.2-2H12v3.9h5.5c-.2 1.3-1 2.4-2.1 3.1l3.2 2.5c1.9-1.7 3.2-4.3 3.2-7.5z"/>'
        '<path fill="#FBBC05" d="M6 14.2c-.2-.7-.4-1.4-.4-2.2s.1-1.5.4-2.2L2.9 7.4A10.1 10.1 0 0 0 1.8 12c0 1.6.4 3.2 1.1 4.6L6 14.2z"/>'
        '<path fill="#34A853" d="M12 22.2c2.8 0 5.1-.9 6.8-2.5l-3.2-2.5c-.9.6-2.1 1-3.6 1-2.8 0-5.2-1.9-6-4.4L2.9 16.2C4.6 19.7 8 22.2 12 22.2z"/>'
        "</svg>"
    ),
    "chrome": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<circle cx="12" cy="12" r="9.5" fill="#EA4335"/>'
        '<path d="M12 12l8.2 4.7A9.5 9.5 0 0 1 7.2 20.2L12 12z" fill="#34A853"/>'
        '<path d="M12 12h9.5a9.5 9.5 0 0 1-1.3 4.7L12 12z" fill="#FBBC05"/>'
        '<path d="M12 7.5h8.3A9.5 9.5 0 0 1 12 21.5L12 12z" fill="#FBBC05" opacity=".9"/>'
        '<circle cx="12" cy="12" r="4.6" fill="#fff"/>'
        '<circle cx="12" cy="12" r="3.4" fill="#4285F4"/>'
        "</svg>"
    ),
    "nvidia": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<rect x="2.5" y="4.5" width="19" height="15" rx="3" fill="#76B900"/>'
        '<path d="M5.5 12c1.8-2.7 4.4-4 7.2-4 2.8 0 5 1.3 6 3.5-1.4 2.4-3.7 3.8-6.4 3.8-2.4 0-4.3-1-5.2-2.5 1.2-1.4 2.9-2.2 4.8-2.2 1.6 0 2.9.6 3.7 1.7-.9.9-2.1 1.4-3.5 1.4-1.2 0-2.1-.4-2.7-1.1" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
        "</svg>"
    ),
    "aws": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<text x="12" y="13" text-anchor="middle" font-family="system-ui,sans-serif" font-weight="800" font-size="8.2" fill="#232F3E">aws</text>'
        '<path d="M4.2 16.3c3.9 2.6 10.6 2.8 15.1.3" fill="none" stroke="#FF9900" stroke-width="2" stroke-linecap="round"/>'
        '<path d="M17.5 15.4l2.4.7-.9 2.3" fill="none" stroke="#FF9900" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        "</svg>"
    ),
    "openai": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<g fill="none" stroke="#10A37F" stroke-width="1.75" stroke-linejoin="round">'
        '<circle cx="12" cy="12" r="3.4"/>'
        '<path d="M12 3.2l5.2 3v6l-5.2 3-5.2-3v-6z"/>'
        '<path d="M12 3.2v5.4M17.2 6.2l-4.7 2.7M17.2 12.2l-4.7-2.7M12 20.8v-5.4M6.8 17.8l4.7-2.7M6.8 11.8l4.7 2.7"/>'
        "</g>"
        "</svg>"
    ),
    "mistral": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<rect x="3" y="4.5" width="3.6" height="3" fill="#F7D046"/><rect x="17.4" y="4.5" width="3.6" height="3" fill="#F7D046"/>'
        '<rect x="3" y="7.5" width="7.2" height="3" fill="#F2A73B"/><rect x="13.8" y="7.5" width="7.2" height="3" fill="#F2A73B"/>'
        '<rect x="3" y="10.5" width="18" height="3" fill="#EE792F"/>'
        '<rect x="3" y="13.5" width="3.6" height="3" fill="#EB5829"/><rect x="10.2" y="13.5" width="3.6" height="3" fill="#EB5829"/><rect x="17.4" y="13.5" width="3.6" height="3" fill="#EB5829"/>'
        '<rect x="3" y="16.5" width="3.6" height="3" fill="#EA3323"/><rect x="17.4" y="16.5" width="3.6" height="3" fill="#EA3323"/>'
        "</svg>"
    ),
    "meta": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<path d="M4.2 15.8c0-3.3 2.1-7.6 4.5-7.6 1.7 0 2.7 1.6 3.5 3.1.9-1.5 2-3.1 3.7-3.1 2.4 0 3.9 4.2 3.9 7.6 0 1.8-.9 2.7-2.1 2.7-1.7 0-2.8-1.6-4.8-5.1l-.7-1.2-.8 1.3c-1.9 3.3-3.1 5-4.8 5-1.4 0-2.4-.9-2.4-2.7z" fill="none" stroke="#0081FB" stroke-width="2.1" stroke-linejoin="round"/>'
        "</svg>"
    ),
    "cloudflare": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<path d="M17.3 17.5H6.2a3.3 3.3 0 0 1-.4-6.6 4.7 4.7 0 0 1 9.1-1.1 3.8 3.8 0 0 1 2.4 7.7z" fill="#F38020"/>'
        '<path d="M18.6 11.7a2.8 2.8 0 0 1 1.7 5.8h-3.4" fill="none" stroke="#FAAD3F" stroke-width="1.8" stroke-linecap="round"/>'
        "</svg>"
    ),
    "vercel": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<path d="M12 4.5L21 19.5H3L12 4.5z" fill="#111111"/>'
        "</svg>"
    ),
    "cursor": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<polygon points="12,2.5 20.5,7.3 20.5,16.7 12,21.5 3.5,16.7 3.5,7.3" fill="#141518"/>'
        '<polygon points="12,2.5 20.5,7.3 12,12 3.5,7.3" fill="#3F4452"/>'
        '<polygon points="12,12 20.5,7.3 20.5,16.7 12,21.5" fill="#23262F"/>'
        '<path d="M8.8 8.8l8.2 3.2-4.6 1.5-1.4 4.5z" fill="#FFFFFF"/>'
        "</svg>"
    ),
    "ibm": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<rect x="2.5" y="5" width="19" height="14" rx="2.5" fill="#054ADA"/>'
        '<text x="12" y="14.7" text-anchor="middle" font-family="Georgia,serif" font-weight="700" font-size="8.4" letter-spacing="0.6" fill="#FFFFFF">IBM</text>'
        "</svg>"
    ),
    "ovh": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<path d="M4.2 16.5L8.2 6.8h3.4l-4 9.7H4.2z" fill="#000E9C"/>'
        '<path d="M13 16.5l4-9.7h3.2l-4 9.7H13z" fill="#0050D7"/>'
        '<path d="M8.8 12.2h6.2l-1.2 2.8H7.6z" fill="#0050D7"/>'
        "</svg>"
    ),
    "alibaba": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<path d="M7 7.5H5.5a2 2 0 0 0-2 2v5a2 2 0 0 0 2 2H7M17 7.5h1.5a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2H17" fill="none" stroke="#FF6A00" stroke-width="2.2" stroke-linecap="round"/>'
        '<path d="M8.5 12h7" stroke="#FF6A00" stroke-width="2.2" stroke-linecap="round"/>'
        "</svg>"
    ),
    "tencent": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<path d="M6.8 17.2h10.8a3.4 3.4 0 0 0 .5-6.7 5.2 5.2 0 0 0-10-1.3 3.8 3.8 0 0 0-1.3 8z" fill="#0052D9"/>'
        '<path d="M9 13h6" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/>'
        "</svg>"
    ),
    "linux-foundation": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<path d="M4 4h16v16h-4V8H4V4z" fill="#003778"/>'
        '<path d="M4 10h4v6h6v4H4V10z" fill="#009ADE"/>'
        "</svg>"
    ),
    "langchain": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<rect x="3" y="3" width="18" height="18" rx="4" fill="#1C3C3C"/>'
        '<path d="M8.5 14.5l3-3m1-1l3-3" stroke="#5EEAD4" stroke-width="2" stroke-linecap="round"/>'
        '<circle cx="8" cy="15" r="2.2" fill="none" stroke="#FFFFFF" stroke-width="1.8"/>'
        '<circle cx="16" cy="9" r="2.2" fill="none" stroke="#FFFFFF" stroke-width="1.8"/>'
        "</svg>"
    ),
    "mlflow": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<path d="M12 3.5a8.5 8.5 0 1 0 8.2 10.6" fill="none" stroke="#0194E2" stroke-width="2.3" stroke-linecap="round"/>'
        '<path d="M12 3.5a8.5 8.5 0 0 1 8 5.8" fill="none" stroke="#43C5F4" stroke-width="2.3" stroke-linecap="round"/>'
        '<polygon points="18.2,10.5 21.8,9.6 20,6.4" fill="#0194E2"/>'
        '<circle cx="12" cy="12" r="2.4" fill="#0194E2"/>'
        "</svg>"
    ),
    "copilotkit": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<rect x="3" y="3" width="18" height="18" rx="5" fill="#4F46E5"/>'
        '<path d="M8 10.2c0-1.2 1-2.2 2.2-2.2h3.6c1.2 0 2.2 1 2.2 2.2v3.6c0 1.2-1 2.2-2.2 2.2h-3.6c-1.2 0-2.2-1-2.2-2.2v-3.6z" fill="none" stroke="#FFFFFF" stroke-width="1.8"/>'
        '<circle cx="10.5" cy="12" r="1" fill="#A5F3FC"/><circle cx="13.5" cy="12" r="1" fill="#A5F3FC"/>'
        "</svg>"
    ),
    "spotify": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<circle cx="12" cy="12" r="9.5" fill="#1DB954"/>'
        '<path d="M7.3 9.7c3-.8 6.8-.6 9.6.8M8 12.8c2.4-.6 5.5-.4 7.8.7M8.8 15.7c1.9-.4 4.3-.3 6.2.6" fill="none" stroke="#FFFFFF" stroke-width="1.6" stroke-linecap="round"/>'
        "</svg>"
    ),
    "dolt": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<rect x="3" y="3" width="18" height="18" rx="4" fill="#1E3A8A"/>'
        '<circle cx="8.5" cy="8" r="1.7" fill="#93C5FD"/><circle cx="8.5" cy="16" r="1.7" fill="#FFFFFF"/><circle cx="15.5" cy="12" r="1.7" fill="#60A5FA"/>'
        '<path d="M8.5 9.7v4.6M10.2 8.7l3.7 2.4M10.2 15.3l3.7-2.4" stroke="#FFFFFF" stroke-width="1.5"/>'
        "</svg>"
    ),
    "gsap": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<rect x="2.5" y="4.5" width="19" height="15" rx="3.5" fill="#0E100F"/>'
        '<text x="12" y="14.5" text-anchor="middle" font-family="system-ui,sans-serif" font-weight="800" font-size="6.4" fill="#0AE448">GSAP</text>'
        "</svg>"
    ),
    "inr": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<path d="M18.5 5.5C11.5 5.5 6.5 9.5 6 17.5c6.8-.2 12-4.2 12.5-12z" fill="#15803D"/>'
        '<path d="M6 17.5c2.8-3.2 6.2-6 10-8.2" stroke="#ECFDF5" stroke-width="1.6" stroke-linecap="round"/>'
        "</svg>"
    ),
    "semgrep": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<circle cx="7.6" cy="12" r="4" fill="none" stroke="#2BB673" stroke-width="2.1"/>'
        '<circle cx="12" cy="12" r="4" fill="none" stroke="#16A34A" stroke-width="2.1"/>'
        '<circle cx="16.4" cy="12" r="4" fill="none" stroke="#0F766E" stroke-width="2.1"/>'
        "</svg>"
    ),
    "trivy": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<path d="M12 3l7.5 3.6v5.2c0 4.4-3.1 7.9-7.5 9.2-4.4-1.3-7.5-4.8-7.5-9.2V6.6L12 3z" fill="#1904DA"/>'
        '<path d="M8.2 9.5h7.6M12 9.5v6.8" stroke="#38BDF8" stroke-width="2.2" stroke-linecap="round"/>'
        "</svg>"
    ),
    "snyk": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<path d="M12 3l7.5 3.4v5.5c0 4.5-3.2 7.8-7.5 9.1-4.3-1.3-7.5-4.6-7.5-9.1V6.4L12 3z" fill="#4C4A73"/>'
        '<path d="M9 10.2c0-1.1 1.2-1.8 3-1.8s3 .7 3 1.7c0 2.2-6 1.5-6 3.8 0 1.1 1.3 1.9 3 1.9s3-.7 3-1.8" fill="none" stroke="#FFFFFF" stroke-width="1.9" stroke-linecap="round"/>'
        "</svg>"
    ),
    "trufflehog": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<circle cx="12" cy="12" r="9.2" fill="#B45309"/>'
        '<circle cx="12" cy="12" r="4.8" fill="#FEF3C7"/>'
        '<circle cx="10.4" cy="12" r="1.1" fill="#78350F"/><circle cx="13.6" cy="12" r="1.1" fill="#78350F"/>'
        "</svg>"
    ),
    "nuclei": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<ellipse cx="12" cy="12" rx="8.5" ry="3.8" transform="rotate(35 12 12)" fill="none" stroke="#111827" stroke-width="1.6"/>'
        '<ellipse cx="12" cy="12" rx="8.5" ry="3.8" transform="rotate(-35 12 12)" fill="none" stroke="#111827" stroke-width="1.6"/>'
        '<circle cx="12" cy="12" r="2.6" fill="#2563EB"/>'
        "</svg>"
    ),
    "cisco": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<g stroke="#049FD9" stroke-width="2" stroke-linecap="round">'
        '<line x1="4" y1="10" x2="4" y2="14"/><line x1="7.2" y1="7.5" x2="7.2" y2="14"/>'
        '<line x1="10.4" y1="5.5" x2="10.4" y2="15.5"/><line x1="13.6" y1="5.5" x2="13.6" y2="15.5"/>'
        '<line x1="16.8" y1="7.5" x2="16.8" y2="14"/><line x1="20" y1="10" x2="20" y2="14"/>'
        "</g>"
        "</svg>"
    ),
    "git": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<rect x="5" y="5" width="14" height="14" rx="2.5" transform="rotate(45 12 12)" fill="#F05032"/>'
        '<circle cx="10" cy="9.5" r="1.4" fill="#fff"/><circle cx="10" cy="15.5" r="1.4" fill="#fff"/><circle cx="14.5" cy="12.5" r="1.4" fill="#fff"/>'
        '<path d="M10 10.9v3.2M11.1 10.3l2.3 1.5" stroke="#fff" stroke-width="1.4"/>'
        "</svg>"
    ),
    "litellm": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<rect x="3" y="3" width="18" height="18" rx="4" fill="#B83227"/>'
        '<path d="M7.5 8.5h9M7.5 12h6.5M7.5 15.5h9" stroke="#FFFFFF" stroke-width="1.9" stroke-linecap="round"/>'
        '<circle cx="16.8" cy="12" r="1.6" fill="#FDE047"/>'
        "</svg>"
    ),
    "firecrawl": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<path d="M12.5 3.2c1.2 2.8 4.8 4.4 4.8 9.1 0 3.7-2.6 6.7-5.9 6.7-3.3 0-5.7-2.7-5.7-6.1 0-2.5 1.4-4.7 3.2-6.1-.2 1.8.6 3 1.7 3.4-.3-2.5.4-5.1 1.9-7z" fill="#FF4F00"/>'
        '<path d="M11.7 12.2c1.3 1 2.2 2.2 2.2 3.7 0 1.4-1 2.4-2.3 2.4s-2.3-1-2.3-2.4c0-1.4 1-2.7 2.4-3.7z" fill="#FDBA74"/>'
        "</svg>"
    ),
    "apify": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<polygon points="4,17 10,4.5 13.5,14.5" fill="#00A86B"/>'
        '<polygon points="10,4.5 19.5,9.5 13.5,14.5" fill="#FF9012"/>'
        '<polygon points="13.5,14.5 19.5,9.5 16.8,19" fill="#0066FF"/>'
        "</svg>"
    ),
    "huggingface": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<circle cx="12" cy="12" r="9.2" fill="#FFAE00"/>'
        '<circle cx="9" cy="10.2" r="1.2" fill="#23160F"/><circle cx="15" cy="10.2" r="1.2" fill="#23160F"/>'
        '<path d="M8.2 13.8c1.1 1.8 6.5 1.8 7.6 0" fill="none" stroke="#23160F" stroke-width="1.6" stroke-linecap="round"/>'
        "</svg>"
    ),
    "unsloth": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<rect x="3" y="3" width="18" height="18" rx="5" fill="#10B981"/>'
        '<path d="M8 8.5v4.5a4 4 0 0 0 8 0V8.5" fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round"/>'
        "</svg>"
    ),
    "heygen": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<rect x="3" y="3" width="18" height="18" rx="4.5" fill="#5B47FB"/>'
        '<polygon points="9.5,8 17,12 9.5,16" fill="#FFFFFF"/>'
        "</svg>"
    ),
    "rust": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<circle cx="12" cy="12" r="7.5" fill="none" stroke="#B7410E" stroke-width="2.4" stroke-dasharray="3 2"/>'
        '<circle cx="12" cy="12" r="4.2" fill="#B7410E"/>'
        '<text x="12" y="14.2" text-anchor="middle" font-family="Georgia,serif" font-weight="700" font-size="7" fill="#fff">R</text>'
        "</svg>"
    ),
    "openspec": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<rect x="3" y="3" width="18" height="18" rx="4" fill="#0F766E"/>'
        '<path d="M8.8 8.5L5.8 12l3 3.5M15.2 8.5l3 3.5-3 3.5M13 7.8l-2 8.4" fill="none" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        "</svg>"
    ),
    "serena": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<rect x="3" y="3" width="18" height="18" rx="4" fill="#1E40AF"/>'
        '<path d="M7.5 9.2h9M7.5 12h6M7.5 14.8h9" stroke="#BFDBFE" stroke-width="1.7" stroke-linecap="round"/>'
        '<circle cx="16.2" cy="12" r="1.7" fill="#FDE047"/>'
        "</svg>"
    ),
    "paperclip": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<path d="M16.5 7.5l-7.2 7.2a2.2 2.2 0 1 0 3.1 3.1l7.6-7.6a3.8 3.8 0 0 0-5.4-5.4L6.8 12.6a5.4 5.4 0 0 0 7.6 7.6l6.2-6.2" fill="none" stroke="#B83227" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
        "</svg>"
    ),
    "arxiv": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<rect x="3" y="3" width="18" height="18" rx="3.5" fill="#B31B1B"/>'
        '<path d="M8 7.5l8 9M16 7.5l-8 9" stroke="#FFFFFF" stroke-width="2.1" stroke-linecap="round"/>'
        "</svg>"
    ),
    "medium": (
        '<svg viewBox="0 0 24 24" aria-hidden="true">'
        '<circle cx="7.4" cy="12" r="4.4" fill="#141518"/>'
        '<ellipse cx="14.7" cy="12" rx="2.3" ry="4.1" fill="#141518"/>'
        '<ellipse cx="19.2" cy="12" rx="1.1" ry="3.7" fill="#141518"/>'
        "</svg>"
    ),
}

CSS = """
:root{
  --bg:#F6F3EC;
  --surface:#FFFFFF;
  --row-alt:#F1EDE4;
  --hover:#EAE4D8;
  --border:#E2DDD2;
  --border-strong:#CBC4B5;
  --logo-border:#DFDAD0;
  --ink:#141519;
  --ink-2:#474B57;
  --ink-3:#6B6F7B;
  --ink-panel:#181B22;
  --ink-panel-2:#232732;
  --ink-panel-text:#F4F1EA;
  --ink-panel-muted:#B8B4AA;
  --accent:#1D44B8;
  --accent-hover:#173694;
  --accent-soft:#EBF0FE;
  --ok:#146347;
  --ok-bg:#E8F6F0;
  --info:#1D44B8;
  --info-bg:#EBF0FE;
  --warn:#914E08;
  --warn-bg:#FDF3E1;
  --danger:#B83227;
  --danger-bg:#FDF1EF;
  --danger-border:#F1CBC6;
  --shadow-sm:0 1px 2px rgba(20,21,25,.05);
  --shadow-card:0 2px 8px rgba(20,21,25,.05);
  --shadow-drawer:-16px 0 42px rgba(15,17,22,.16);
  --radius:9px;
  --serif:Georgia,"Iowan Old Style","Palatino Linotype",Palatino,serif;
  --sans:"Segoe UI Variable Text","Segoe UI",system-ui,-apple-system,Roboto,sans-serif;
  --mono:ui-monospace,SFMono-Regular,Consolas,monospace;
}
:root[data-theme="dark"]{
  --bg:#101216;
  --surface:#171A21;
  --row-alt:#1C2029;
  --hover:#232834;
  --border:#282D3A;
  --border-strong:#3A4154;
  --logo-border:#383F50;
  --ink:#F3EFE8;
  --ink-2:#B5BAC8;
  --ink-3:#878E9F;
  --ink-panel:#1F2430;
  --ink-panel-2:#282E3D;
  --ink-panel-text:#F5F2EB;
  --ink-panel-muted:#B6BAC7;
  --accent:#7AA2FF;
  --accent-hover:#A3BFFF;
  --accent-soft:#19253F;
  --ok:#6EE7B7;
  --ok-bg:#112922;
  --info:#93C5FD;
  --info-bg:#17253E;
  --warn:#FCD34D;
  --warn-bg:#2E2411;
  --danger:#F88D84;
  --danger-bg:#2A1617;
  --danger-border:#5B2A28;
  --shadow-sm:0 1px 2px rgba(0,0,0,.3);
  --shadow-card:0 2px 10px rgba(0,0,0,.35);
  --shadow-drawer:-16px 0 44px rgba(0,0,0,.58);
}

*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:92px}
body{
  margin:0;
  background:var(--bg);
  color:var(--ink);
  font:15px/1.58 var(--sans);
  -webkit-font-smoothing:antialiased;
  overflow-x:clip;
}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
code{
  font-family:var(--mono);
  font-size:.86em;
  background:var(--row-alt);
  padding:1px 5px;
  border-radius:4px;
  border:1px solid var(--border);
}
button,input,select{font:inherit;color:inherit}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}

/* Reading progress hairline (GPU-only scaleX) */
.read-progress{
  position:fixed;
  top:0;left:0;right:0;
  height:2.5px;
  background:var(--accent);
  transform-origin:0 50%;
  transform:scaleX(0);
  z-index:60;
  pointer-events:none;
}

/* --- Masthead --- */
.masthead{
  background:var(--surface);
  border-bottom:1px solid var(--border);
}
.masthead-inner{
  max-width:1180px;
  margin:0 auto;
  padding:13px 28px;
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:16px;
  flex-wrap:wrap;
}
.brand{
  display:flex;
  align-items:center;
  gap:10px;
  font-weight:700;
  font-size:13px;
  letter-spacing:.08em;
  text-transform:uppercase;
}
.brand-mark{
  width:22px;height:22px;border-radius:5px;
  background:var(--ink);
  color:var(--bg);
  display:grid;place-items:center;
  font:700 12px/1 var(--serif);
  flex-shrink:0;
}
.brand-date{
  color:var(--ink-3);
  font-weight:500;
  letter-spacing:.04em;
}

/* Segmented persona switcher */
.persona-switch{
  display:inline-flex;
  background:var(--row-alt);
  border:1px solid var(--border);
  border-radius:999px;
  padding:3px;
  gap:2px;
}
.persona-btn{
  border:0;
  background:transparent;
  color:var(--ink-2);
  padding:6px 15px;
  border-radius:999px;
  font-size:13.5px;
  font-weight:500;
  cursor:pointer;
  transition:background .15s ease,color .15s ease;
}
.persona-btn:hover{color:var(--ink)}
.persona-btn.actif{
  background:var(--surface);
  color:var(--ink);
  font-weight:650;
  box-shadow:var(--shadow-sm);
}

.masthead-actions{display:flex;align-items:center;gap:8px}
.cmd-trigger{
  display:inline-flex;align-items:center;gap:8px;
  border:1px solid var(--border-strong);
  background:var(--bg);
  color:var(--ink-2);
  padding:5px 11px;
  border-radius:7px;
  font-size:13px;
  cursor:pointer;
  transition:border-color .15s ease,color .15s ease;
}
.cmd-trigger:hover{border-color:var(--accent);color:var(--ink)}
.kbd{
  font-family:var(--mono);
  font-size:11px;
  font-weight:600;
  padding:1px 5px;
  border-radius:4px;
  background:var(--surface);
  border:1px solid var(--border-strong);
  color:var(--ink-3);
}
.theme-btn{
  display:inline-flex;align-items:center;gap:6px;
  border:1px solid var(--border-strong);
  background:var(--surface);
  color:var(--ink-2);
  padding:5px 11px;
  border-radius:7px;
  font-size:13px;
  cursor:pointer;
  transition:border-color .15s ease,color .15s ease;
}
.theme-btn:hover{border-color:var(--ink);color:var(--ink)}
.theme-btn svg{width:14px;height:14px;flex-shrink:0}

/* --- Main Editorial Canvas --- */
.container{max-width:1180px;margin:0 auto;padding:0 28px 96px}

.hero{
  padding:42px 0 30px;
  border-bottom:1px solid var(--border);
}
.kicker-row{
  display:flex;align-items:center;gap:12px;margin-bottom:14px;
}
.kicker{
  font-size:11.5px;
  font-weight:700;
  text-transform:uppercase;
  letter-spacing:.14em;
  color:var(--danger);
}
.kicker-rule{flex:1;height:1px;background:var(--border);max-width:140px}
.hero h1{
  margin:0 0 14px;
  font-family:var(--serif);
  font-size:clamp(1.95rem,3.4vw,2.75rem);
  line-height:1.09;
  letter-spacing:-.026em;
  font-weight:400;
  max-width:25ch;
  color:var(--ink);
}
.hero h1 em{font-style:italic;color:var(--accent)}
.hero-sub{
  margin:0 0 30px;
  color:var(--ink-2);
  font-size:15.5px;
  line-height:1.58;
  max-width:74ch;
}

/* Editorial Swiss KPI strip */
.metrics{
  display:grid;
  grid-template-columns:repeat(4,minmax(0,1fr));
  gap:20px;
  padding-top:18px;
  border-top:2px solid var(--ink);
}
.metric{
  padding-left:18px;
  border-left:1px solid var(--border);
}
.metric:first-child{padding-left:0;border-left:0}
.metric-val{
  font-family:var(--serif);
  font-size:2.25rem;
  font-weight:400;
  line-height:1;
  letter-spacing:-.03em;
  font-variant-numeric:tabular-nums;
  color:var(--ink);
}
.metric-val.is-danger{color:var(--danger)}
.metric-val.is-accent{color:var(--accent)}
.metric-lbl{
  margin-top:6px;
  font-size:13px;
  color:var(--ink-2);
  line-height:1.35;
}

/* --- Executive Bento Grid (CTO view) --- */
.bento-exec{
  display:grid;
  grid-template-columns:minmax(0,1.42fr) minmax(0,1fr);
  gap:16px;
  margin:26px 0 6px;
}
.bento-tile{
  background:var(--surface);
  border:1px solid var(--border);
  border-radius:var(--radius);
  padding:20px 22px;
  box-shadow:var(--shadow-card);
  display:flex;
  flex-direction:column;
  min-width:0;
}
.bento-col{display:flex;flex-direction:column;gap:16px;min-width:0}
.bento-risks{
  border-top:2.5px solid var(--danger);
  background:var(--surface);
}
.bento-eyebrow{
  display:flex;align-items:center;justify-content:space-between;gap:8px;
  font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.11em;
  color:var(--ink-3);
  margin-bottom:8px;
}
.bento-risks .bento-eyebrow{color:var(--danger)}
.bento-title{
  margin:0 0 6px;
  font-family:var(--serif);
  font-size:1.32rem;
  font-weight:400;
  line-height:1.2;
  letter-spacing:-.018em;
}
.bento-lead{
  margin:0 0 14px;
  font-size:13.3px;
  color:var(--ink-2);
  line-height:1.45;
}
.risk-list{
  display:flex;flex-direction:column;
  border-top:1px solid var(--border);
}
.risk-row{
  width:100%;
  display:grid;
  grid-template-columns:30px minmax(0,1fr) 16px;
  align-items:start;
  gap:12px;
  padding:10px 6px;
  border:0;
  border-bottom:1px solid var(--border);
  background:transparent;
  text-align:left;
  cursor:pointer;
  transition:background .12s ease;
}
.risk-row:last-child{border-bottom:0;padding-bottom:2px}
.risk-row:hover{background:var(--danger-bg);border-radius:6px}
.risk-head{
  display:flex;align-items:baseline;gap:8px;flex-wrap:wrap;margin-bottom:2px;
}
.risk-name{font-weight:700;font-size:13.8px;color:var(--ink)}
.risk-tag{
  font-family:var(--mono);
  font-size:11px;font-weight:600;
  color:var(--danger);
  background:var(--danger-bg);
  padding:1px 6px;border-radius:4px;
}
.risk-impact{
  font-size:12.8px;color:var(--ink-2);line-height:1.42;
}

/* Dark editorial contrast tile (Pièges licences) */
.bento-dark{
  background:var(--ink-panel);
  color:var(--ink-panel-text);
  border-color:transparent;
}
.bento-dark .bento-eyebrow{color:#F29B8E}
.bento-dark .bento-title{color:var(--ink-panel-text)}
.bento-dark .bento-lead{color:var(--ink-panel-muted)}
.trap-list{
  list-style:none;margin:0 0 14px;padding:0;
  display:flex;flex-direction:column;gap:7px;
  font-size:13px;
}
.trap-list li{
  display:flex;justify-content:space-between;align-items:baseline;gap:10px;
  padding-bottom:6px;border-bottom:1px solid rgba(255,255,255,.1);
}
.trap-list li:last-child{border-bottom:0;padding-bottom:0}
.trap-btn{
  border:0;background:none;padding:0;color:var(--ink-panel-text);
  font-weight:650;cursor:pointer;text-align:left;
}
.trap-btn:hover{text-decoration:underline}
.trap-why{color:var(--ink-panel-muted);font-size:12px;text-align:right;white-space:nowrap}
.bento-cta{
  align-self:flex-start;
  border:1px solid rgba(255,255,255,.28);
  background:rgba(255,255,255,.06);
  color:var(--ink-panel-text);
  padding:6px 12px;border-radius:7px;
  font-size:12.5px;font-weight:600;cursor:pointer;
  transition:background .14s ease,border-color .14s ease;
}
.bento-cta:hover{background:rgba(255,255,255,.14);border-color:rgba(255,255,255,.55)}

/* Honest portability & Copilot tile */
.port-bar{
  display:flex;height:8px;border-radius:999px;overflow:hidden;
  background:var(--row-alt);margin:8px 0 10px;gap:2px;
}
.port-seg-hors{background:#8A8F9D}
.port-seg-std{background:var(--ok)}
.port-seg-hooks{background:#C67D1A}
.port-seg-rest{background:var(--danger)}
.port-legend{
  display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px 12px;
  font-size:12.3px;color:var(--ink-2);margin-bottom:10px;
}
.port-legend span{display:flex;align-items:center;gap:6px}
.port-dot{width:8px;height:8px;border-radius:2px;flex-shrink:0}
.port-foot{
  margin-top:auto;
  padding-top:9px;border-top:1px solid var(--border);
  font-size:12.5px;color:var(--ink-2);line-height:1.45;
}
.port-foot strong{color:var(--ink)}

/* --- Sticky Control Strip --- */
.controls-wrap{
  position:sticky;
  top:0;
  z-index:20;
  background:color-mix(in srgb,var(--bg) 94%,transparent);
  backdrop-filter:blur(8px);
  border-bottom:1px solid var(--border);
  margin:22px -28px 34px;
  padding:12px 28px;
}
.controls{
  display:flex;
  align-items:center;
  gap:9px;
  flex-wrap:wrap;
}
.scope-switch{
  display:inline-flex;
  background:var(--row-alt);
  border:1px solid var(--border-strong);
  border-radius:8px;
  padding:2px;
  gap:2px;
}
.scope-btn{
  border:0;background:transparent;color:var(--ink-2);
  padding:5px 11px;border-radius:6px;
  font-size:12.8px;font-weight:500;cursor:pointer;
  white-space:nowrap;
  transition:background .14s ease,color .14s ease;
}
.scope-btn:hover{color:var(--ink)}
.scope-btn.actif{
  background:var(--ink);
  color:var(--bg);
  font-weight:650;
}
.search-input{
  flex:1 1 200px;
  min-width:170px;
  padding:6px 11px;
  border:1px solid var(--border-strong);
  border-radius:7px;
  background:var(--surface);
  font-size:13.8px;
  transition:border-color .14s ease,box-shadow .14s ease;
}
.search-input:focus{
  outline:none;
  border-color:var(--accent);
  box-shadow:0 0 0 3px var(--accent-soft);
}
.select-clean{
  padding:6px 10px;
  border:1px solid var(--border-strong);
  border-radius:7px;
  background:var(--surface);
  font-size:13.2px;
  color:var(--ink-2);
  cursor:pointer;
}
.chip-toggle{
  padding:5px 11px;
  border-radius:999px;
  border:1px solid var(--border-strong);
  background:var(--surface);
  color:var(--ink-2);
  font-size:12.8px;
  font-weight:500;
  cursor:pointer;
  transition:background .14s ease,border-color .14s ease,color .14s ease;
  white-space:nowrap;
}
.chip-toggle:hover{border-color:var(--ink);color:var(--ink)}
.chip-toggle.actif{
  background:var(--ink);
  border-color:var(--ink);
  color:var(--bg);
}
.chip-toggle.chip-rev.actif{
  background:var(--accent);
  border-color:var(--accent);
  color:#fff;
}
.chip-toggle.chip-alert.actif{
  background:var(--danger);
  border-color:var(--danger);
  color:#fff;
}
.controls-meta{
  margin-left:auto;
  display:flex;
  align-items:center;
  gap:10px;
  font-size:12.8px;
  color:var(--ink-3);
  font-variant-numeric:tabular-nums;
}
.btn-link{
  border:0;background:transparent;color:var(--accent);
  font-size:13px;font-weight:600;cursor:pointer;padding:0;
}
.btn-link:hover{text-decoration:underline}

.subbar{
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:14px;
  flex-wrap:wrap;
  margin-top:9px;
}
.jump-nav{
  display:flex;
  gap:16px;
  flex-wrap:wrap;
  font-size:12.5px;
  color:var(--ink-3);
  align-items:center;
}
.jump-nav a{color:var(--ink-2);font-weight:500}
.jump-nav a:hover{color:var(--accent)}

/* --- Decision Tiers (Swiss Editorial Hierarchy) --- */
.tier{margin-top:44px}
.tier:first-of-type{margin-top:6px}
.tier-header{
  display:flex;
  align-items:baseline;
  justify-content:space-between;
  gap:16px;
  padding-bottom:10px;
  border-bottom:2px solid var(--ink);
  margin-bottom:18px;
  flex-wrap:wrap;
}
.tier-title-wrap{display:flex;align-items:baseline;gap:14px;flex-wrap:wrap}
.tier-num{
  font-family:var(--serif);
  font-size:1.55rem;
  font-weight:400;
  font-variant-numeric:tabular-nums;
  color:var(--danger);
  line-height:1;
}
.tier h2{
  margin:0;
  font-family:var(--serif);
  font-size:1.52rem;
  font-weight:400;
  letter-spacing:-.02em;
  line-height:1.18;
}
.tier-count{
  font-size:13px;
  color:var(--ink-3);
  font-variant-numeric:tabular-nums;
  font-weight:600;
}
.tier-intro{
  margin:-8px 0 20px;
  color:var(--ink-2);
  font-size:14.2px;
  max-width:80ch;
}

/* --- Brand Logo & Editorial Monogram Plates --- */
.logo-plate{
  width:32px;height:32px;
  border-radius:7px;
  background:#FFFFFF;
  border:1px solid var(--logo-border);
  display:grid;place-items:center;
  flex-shrink:0;
  padding:4px;
  box-shadow:0 1px 1px rgba(0,0,0,.04);
}
.logo-plate svg{width:100%;height:100%;display:block}
.logo-plate.is-sm{width:28px;height:28px;border-radius:6px;padding:3.5px}
.logo-plate.is-lg{width:44px;height:44px;border-radius:10px;padding:6px}
.logo-plate.is-xs{width:17px;height:17px;border-radius:4px;padding:1.5px;border-color:var(--border)}

.logo-mono{
  width:32px;height:32px;
  border-radius:7px;
  border:1px solid var(--border-strong);
  background:var(--row-alt);
  color:var(--ink);
  display:grid;place-items:center;
  flex-shrink:0;
  font:700 11.5px/1 var(--serif);
  letter-spacing:.03em;
}
.logo-mono.is-sm{width:28px;height:28px;font-size:10.5px;border-radius:6px}
.logo-mono.is-lg{width:44px;height:44px;font-size:15px;border-radius:10px}
.logo-mono.is-xs{width:17px;height:17px;font-size:8px;border-radius:4px;font-family:var(--sans)}
.logo-mono.dom-securite{background:#F5ECEB;color:#7C241D;border-color:#E5C8C4}
.logo-mono.dom-sdlc{background:#ECEFF6;color:#1C3468;border-color:#CBD4E6}
.logo-mono.dom-finops{background:#F5F0E4;color:#6E440E;border-color:#E1D4BA}
.logo-mono.dom-slm{background:#EAF2EE;color:#174F3A;border-color:#C5DBCF}
.logo-mono.dom-rag-front{background:#EFECE6;color:#3E3A33;border-color:#D6D0C5}
:root[data-theme="dark"] .logo-mono.dom-securite{background:#2D1B1C;color:#F8A59E;border-color:#532C2C}
:root[data-theme="dark"] .logo-mono.dom-sdlc{background:#1B2438;color:#A5C0FA;border-color:#2E3E61}
:root[data-theme="dark"] .logo-mono.dom-finops{background:#2D2516;color:#F3CA7A;border-color:#4F4024}
:root[data-theme="dark"] .logo-mono.dom-slm{background:#162922;color:#86E3BE;border-color:#26493C}
:root[data-theme="dark"] .logo-mono.dom-rag-front{background:#242429;color:#D4D1CA;border-color:#3B3C44}

/* --- Domain Sub-groups & Zebra Rows --- */
.domain-group{margin-bottom:24px}
.domain-label{
  font-size:11.5px;
  font-weight:700;
  text-transform:uppercase;
  letter-spacing:.09em;
  color:var(--ink-3);
  margin:0 0 8px 2px;
  display:flex;
  justify-content:space-between;
}
.list-frame{
  background:var(--surface);
  border:1px solid var(--border);
  border-radius:var(--radius);
  overflow:hidden;
  box-shadow:var(--shadow-sm);
}
.row-item{
  width:100%;
  display:grid;
  grid-template-columns:minmax(220px,268px) minmax(0,1fr) auto 18px;
  align-items:center;
  gap:16px;
  padding:13px 16px;
  border:0;
  border-top:1px solid var(--border);
  background:var(--surface);
  text-align:left;
  cursor:pointer;
  transition:background .12s ease;
}
.row-item:first-child{border-top:0}
.row-item:nth-child(even){background:var(--row-alt)}
.row-item:hover{background:var(--hover)}
.row-item:focus-visible{outline:2px solid var(--accent);outline-offset:-2px}

.row-id{
  display:flex;
  align-items:center;
  gap:11px;
  min-width:0;
}
.row-id-txt{min-width:0}
.row-name{
  display:block;
  font-weight:650;
  color:var(--ink);
  font-size:14px;
  line-height:1.28;
  word-break:break-word;
}
.row-sub{
  display:block;
  font-weight:400;
  font-size:11.8px;
  color:var(--ink-3);
  margin-top:2px;
  white-space:nowrap;
  overflow:hidden;
  text-overflow:ellipsis;
}
.row-desc{
  color:var(--ink-2);
  font-size:13.7px;
  line-height:1.48;
}
.row-desc strong{color:var(--ink);font-weight:600}
.row-signals{
  display:flex;
  align-items:center;
  gap:6px;
  justify-content:flex-end;
  flex-wrap:wrap;
  max-width:210px;
}
.row-arrow{
  color:var(--ink-3);
  font-size:14px;
  transition:transform .16s cubic-bezier(.22,1,.36,1),color .15s ease;
  text-align:right;
}
.row-item:hover .row-arrow{
  transform:translateX(3px);
  color:var(--accent);
}

/* Restrained editorial signal pills (ZERO rainbow soup) */
.sig{
  font-size:11.2px;
  font-weight:600;
  padding:2.5px 8px;
  border-radius:999px;
  white-space:nowrap;
  line-height:1.35;
}
.sig-exc{background:var(--row-alt);color:var(--ink-2);border:1px solid var(--border-strong);font-weight:500}
.sig-copilot{background:var(--ok-bg);color:var(--ok);border:1px solid color-mix(in srgb,var(--ok) 25%,transparent)}
.sig-warn{background:var(--warn-bg);color:var(--warn)}
.sig-rev{background:var(--warn-bg);color:var(--warn)}
.sig-rev-major{background:var(--accent-soft);color:var(--accent)}
.sig-alert{background:var(--danger-bg);color:var(--danger);border:1px solid var(--danger-border)}

/* --- Étage 3 : Pattern Synthesis Grid --- */
.patterns-grid{
  display:grid;
  grid-template-columns:repeat(2,minmax(0,1fr));
  gap:16px;
}
.pattern-card{
  background:var(--surface);
  border:1px solid var(--border);
  border-radius:var(--radius);
  padding:18px 20px;
  box-shadow:var(--shadow-sm);
}
.pattern-card h3{
  margin:0 0 6px;
  font-family:var(--serif);
  font-size:1.12rem;
  font-weight:400;
  letter-spacing:-.01em;
}
.pattern-card p{
  margin:0 0 14px;
  font-size:13.5px;
  color:var(--ink-2);
  line-height:1.5;
}
.pattern-links{display:flex;flex-wrap:wrap;gap:7px}
.pattern-chip{
  display:inline-flex;
  align-items:center;
  gap:6px;
  padding:4px 9px 4px 5px;
  border-radius:7px;
  border:1px solid var(--border);
  background:var(--row-alt);
  color:var(--ink);
  font-size:12.4px;
  font-weight:500;
  cursor:pointer;
  transition:border-color .14s ease,background .14s ease;
}
.pattern-chip:hover{
  border-color:var(--accent);
  background:var(--accent-soft);
  color:var(--accent-hover);
}
.dot-rev{width:6px;height:6px;border-radius:50%;background:var(--accent);display:inline-block}
.dot-alert{width:6px;height:6px;border-radius:50%;background:var(--danger);display:inline-block}

/* --- Étage 4 : Collapsible Rejection Clusters --- */
.reject-stack{display:flex;flex-direction:column;gap:10px}
details.reject-group{
  background:var(--surface);
  border:1px solid var(--border);
  border-radius:var(--radius);
  overflow:hidden;
  box-shadow:var(--shadow-sm);
}
details.reject-group.is-danger{border-color:var(--danger-border)}
details.reject-group.is-danger > summary{background:var(--danger-bg)}
details.reject-group > summary{
  list-style:none;
  cursor:pointer;
  padding:14px 18px;
  display:grid;
  grid-template-columns:minmax(0,1fr) auto 18px;
  align-items:center;
  gap:14px;
  user-select:none;
  transition:background .14s ease;
}
details.reject-group > summary::-webkit-details-marker{display:none}
details.reject-group > summary:hover{background:var(--hover)}
details.reject-group.is-danger > summary:hover{background:color-mix(in srgb,var(--danger-bg) 82%,var(--danger-border))}
.rej-title{font-weight:650;font-size:14.5px;color:var(--ink)}
details.reject-group.is-danger .rej-title{color:var(--danger)}
.rej-preview{display:block;font-size:12.8px;color:var(--ink-3);margin-top:2px}
.rej-count{
  font-size:12.5px;font-weight:700;font-variant-numeric:tabular-nums;
  color:var(--ink-2);background:var(--surface);
  border:1px solid var(--border);padding:2px 10px;border-radius:999px;
}
.rej-chev{
  color:var(--ink-3);
  transition:transform .2s cubic-bezier(.22,1,.36,1);
  text-align:center;
}
details.reject-group[open] .rej-chev{transform:rotate(90deg)}
.reject-body{border-top:1px solid var(--border)}
.reject-desc{
  padding:10px 18px;font-size:13.2px;color:var(--ink-2);
  background:var(--row-alt);border-bottom:1px solid var(--border);
}

/* Executive Brief footer banner */
.brief-footer{
  margin-top:32px;
  padding:18px 22px;
  border-radius:var(--radius);
  border:1px solid var(--border-strong);
  background:var(--surface);
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:16px;
  flex-wrap:wrap;
}
.brief-footer p{margin:0;font-size:14px;color:var(--ink-2)}
.brief-footer strong{color:var(--ink)}
.btn-primary{
  border:0;
  background:var(--ink);
  color:var(--bg);
  padding:8px 16px;
  border-radius:7px;
  font-size:13.5px;
  font-weight:600;
  cursor:pointer;
  transition:opacity .15s ease;
}
.btn-primary:hover{opacity:.88}

/* --- Diff Mode (Révisions Claude Code) --- */
.diff-head{
  display:grid;
  grid-template-columns:minmax(210px,250px) minmax(0,1fr) minmax(0,1.2fr) 18px;
  gap:16px;padding:10px 16px;background:var(--row-alt);
  border-bottom:1px solid var(--border);
  font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:var(--ink-3);
}
.diff-row{
  width:100%;
  display:grid;
  grid-template-columns:minmax(210px,250px) minmax(0,1fr) minmax(0,1.2fr) 18px;
  align-items:start;gap:16px;padding:13px 16px;border:0;
  border-top:1px solid var(--border);background:var(--surface);
  text-align:left;cursor:pointer;transition:background .12s ease;
}
.diff-row:first-child{border-top:0}
.diff-row:nth-child(even){background:var(--row-alt)}
.diff-row:hover{background:var(--hover)}
.diff-before{color:var(--ink-3);font-size:13.3px;line-height:1.48}
.diff-after{color:var(--ink);font-size:13.5px;line-height:1.48}

/* --- Colleagues Workshops --- */
.atelier-block{margin-bottom:34px}
.atelier-head{
  display:flex;justify-content:space-between;align-items:baseline;
  gap:12px;margin-bottom:8px;flex-wrap:wrap;
  padding-bottom:8px;border-bottom:2px solid var(--ink);
}
.atelier-head h3{
  margin:0;font-family:var(--serif);font-size:1.32rem;font-weight:400;letter-spacing:-.015em;
}
.atelier-duree{
  font-size:12px;font-weight:600;color:var(--accent);
  background:var(--accent-soft);padding:3px 10px;border-radius:999px;
}
.atelier-desc{margin:10px 0 14px;font-size:14.2px;color:var(--ink-2)}
details.atelier-more{margin-top:8px;font-size:13.5px}
details.atelier-more > summary{cursor:pointer;color:var(--ink-3);padding:6px 2px;font-weight:500}
details.atelier-more > summary:hover{color:var(--accent)}

/* --- Slide-Over Detail Drawer (<dialog>) --- */
dialog.drawer{
  width:min(640px,100vw);
  max-width:100vw;
  height:100dvh;
  max-height:100dvh;
  margin:0 0 0 auto;
  padding:0;
  border:0;
  border-left:1px solid var(--border);
  background:var(--surface);
  color:var(--ink);
  box-shadow:var(--shadow-drawer);
  overflow:hidden;
  opacity:1;
  transform:translateX(0);
  transition:transform .24s cubic-bezier(.22,1,.36,1),opacity .18s ease;
}
@starting-style{
  dialog.drawer[open]{opacity:0;transform:translateX(26px)}
}
dialog.drawer:focus{outline:none}
dialog.drawer::backdrop{
  background:rgba(16,18,22,.42);
  backdrop-filter:blur(2px);
}
.drawer-shell{display:flex;flex-direction:column;height:100%}
.drawer-top{
  display:flex;align-items:center;justify-content:space-between;gap:10px;
  padding:13px 22px;border-bottom:1px solid var(--border);
  background:var(--surface);flex-shrink:0;
}
.drawer-nav{display:flex;align-items:center;gap:6px}
.icon-btn{
  border:1px solid var(--border-strong);background:var(--surface);color:var(--ink-2);
  padding:5px 10px;border-radius:7px;font-size:12.8px;cursor:pointer;
  transition:border-color .14s ease,color .14s ease,background .14s ease;
}
.icon-btn:hover:not(:disabled){border-color:var(--ink);color:var(--ink)}
.icon-btn:disabled{opacity:.35;cursor:not-allowed}
.icon-btn.is-copied{background:var(--ok-bg);border-color:var(--ok);color:var(--ok);font-weight:600}
.drawer-pos{font-size:12.5px;color:var(--ink-3);font-variant-numeric:tabular-nums;margin:0 4px}
.btn-ext{
  display:inline-flex;align-items:center;gap:5px;
  background:var(--accent);color:#fff;
  padding:6px 12px;border-radius:7px;font-size:12.8px;font-weight:600;
}
.btn-ext:hover{background:var(--accent-hover);text-decoration:none}

.drawer-body{overflow-y:auto;padding:24px 26px 42px;flex:1}
.drawer-head{display:flex;align-items:flex-start;gap:14px;margin-bottom:14px}
.drawer-title{
  margin:0 0 4px;
  font-family:var(--serif);
  font-size:1.55rem;
  font-weight:400;
  line-height:1.18;
  letter-spacing:-.02em;
}
.drawer-meta{
  display:flex;gap:8px;flex-wrap:wrap;align-items:center;
  font-size:12.5px;color:var(--ink-3);
}
.drawer-verdicts{
  display:grid;grid-template-columns:repeat(3,minmax(0,1fr));
  gap:10px;margin:16px 0;
}
.v-cell{padding:10px 12px;border-radius:8px;background:var(--row-alt);border:1px solid var(--border)}
.v-cell-lbl{font-size:10.8px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:var(--ink-3);margin-bottom:4px}
.v-cell-val{font-size:13.5px;font-weight:700}
.v-cell.t-ok{background:var(--ok-bg);border-color:transparent}.v-cell.t-ok .v-cell-val{color:var(--ok)}
.v-cell.t-info{background:var(--info-bg);border-color:transparent}.v-cell.t-info .v-cell-val{color:var(--info)}
.v-cell.t-warn{background:var(--warn-bg);border-color:transparent}.v-cell.t-warn .v-cell-val{color:var(--warn)}
.v-cell.t-ko{background:var(--danger-bg);border-color:transparent}.v-cell.t-ko .v-cell-val{color:var(--danger)}

.drawer-port{
  padding:11px 14px;border-radius:8px;background:var(--row-alt);
  border:1px solid var(--border);font-size:13px;color:var(--ink-2);
  margin-bottom:16px;line-height:1.5;
}
.drawer-port strong{color:var(--ink)}
.drawer-alert{
  padding:12px 14px;border-radius:8px;background:var(--danger-bg);
  border:1px solid var(--danger-border);color:var(--danger);
  font-size:13.4px;line-height:1.52;margin-bottom:18px;
}
.drawer-section{margin-bottom:18px}
.drawer-section h4{
  margin:0 0 6px;font-size:11.5px;font-weight:700;text-transform:uppercase;
  letter-spacing:.08em;color:var(--ink-3);
}
.drawer-section p{margin:0;font-size:14.4px;line-height:1.62;color:var(--ink)}
.drawer-projs{display:flex;gap:6px;flex-wrap:wrap;margin-top:9px}
.proj-tag{
  font-family:var(--mono);font-size:12px;padding:2px 8px;border-radius:5px;
  background:var(--row-alt);border:1px solid var(--border);color:var(--ink-2);
}
.drawer-diff{
  margin-top:20px;padding:14px 16px;border-radius:8px;
  background:var(--accent-soft);font-size:13.5px;line-height:1.55;
}
.drawer-diff.is-ok{background:var(--row-alt);color:var(--ink-2)}
.drawer-diff h4{
  margin:0 0 6px;font-size:11.5px;text-transform:uppercase;letter-spacing:.07em;
  color:var(--accent);
}
.drawer-diff.is-ok h4{color:var(--ok)}
.drawer-diff .old-line{color:var(--ink-3);margin-bottom:6px;font-size:13px}

/* --- Command Palette Ctrl+K (<dialog>) --- */
dialog.cmd-dialog{
  width:min(620px,92vw);
  margin:10vh auto auto;
  padding:0;
  border:1px solid var(--border-strong);
  border-radius:12px;
  background:var(--surface);
  color:var(--ink);
  box-shadow:0 24px 64px rgba(10,12,18,.28);
  overflow:hidden;
}
dialog.cmd-dialog::backdrop{
  background:rgba(16,18,22,.46);
  backdrop-filter:blur(2px);
}
.cmd-top{
  display:flex;align-items:center;gap:10px;
  padding:13px 16px;border-bottom:1px solid var(--border);
}
.cmd-top svg{width:17px;height:17px;color:var(--ink-3);flex-shrink:0}
.cmd-input{
  flex:1;border:0;background:transparent;font-size:15px;color:var(--ink);outline:none;
}
.cmd-results{max-height:54vh;overflow-y:auto;padding:6px}
.cmd-group-lbl{
  font-size:10.5px;font-weight:700;text-transform:uppercase;letter-spacing:.09em;
  color:var(--ink-3);padding:8px 10px 4px;
}
.cmd-item{
  width:100%;display:flex;align-items:center;gap:11px;
  padding:8px 10px;border:0;border-radius:7px;background:transparent;
  text-align:left;cursor:pointer;color:var(--ink);
}
.cmd-item:hover,.cmd-item.is-active{background:var(--accent-soft)}
.cmd-item-main{flex:1;min-width:0}
.cmd-item-name{font-weight:650;font-size:13.8px;display:block}
.cmd-item-desc{
  font-size:12.3px;color:var(--ink-2);display:block;
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis;
}
.cmd-item-meta{font-size:11.5px;color:var(--ink-3);white-space:nowrap}
.cmd-foot{
  display:flex;justify-content:space-between;align-items:center;gap:12px;
  padding:8px 14px;border-top:1px solid var(--border);
  background:var(--row-alt);font-size:11.8px;color:var(--ink-3);
}

/* Subtle GPU-only reveal animation */
.reveal{animation:revealUp .36s cubic-bezier(.22,1,.36,1) both}
@keyframes revealUp{
  from{opacity:0;transform:translateY(8px)}
  to{opacity:1;transform:none}
}

.empty-state{
  text-align:center;padding:52px 24px;background:var(--surface);
  border:1px dashed var(--border-strong);border-radius:var(--radius);color:var(--ink-2);
}

@media (max-width:960px){
  .bento-exec{grid-template-columns:1fr}
}
@media (max-width:860px){
  .container{padding:0 16px 72px}
  .masthead-inner{padding:11px 16px;gap:10px}
  .persona-switch{width:100%;justify-content:space-between;order:3}
  .persona-btn{flex:1;text-align:center;padding:6px 8px;font-size:12.3px;white-space:nowrap}
  .controls-wrap{margin:16px -16px 24px;padding:10px 16px}
  .controls{gap:7px}
  .search-input{flex:1 1 100%;min-width:0}
  .select-clean{flex:1 1 100%;max-width:100%}
  .scope-switch{width:100%}
  .scope-btn{flex:1;text-align:center;padding:5px 8px;font-size:12.2px}
  .hero{padding:28px 0 22px}
  .hero h1{font-size:clamp(1.6rem,7vw,2.05rem);max-width:none}
  .hero-sub{font-size:14.5px;margin-bottom:22px}
  .metrics{grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
  .metric{padding-left:12px}
  .metric:nth-child(3){padding-left:0;border-left:0}
  .metric-val{font-size:1.85rem}
  .bento-tile{padding:16px}
  .port-legend{grid-template-columns:1fr}
  .trap-list li{flex-direction:column;gap:2px}
  .trap-why{text-align:left;white-space:normal}
  .patterns-grid{grid-template-columns:1fr}
  .row-item{grid-template-columns:minmax(0,1fr) 16px;gap:8px 10px;padding:12px}
  .row-item .row-desc,.row-item .row-signals{grid-column:1 / 2;justify-content:flex-start;max-width:none}
  .row-item .row-arrow{grid-row:1 / 4;grid-column:2 / 3}
  .diff-head{display:none}
  .diff-row{grid-template-columns:minmax(0,1fr) 16px;gap:8px}
  .drawer-verdicts{grid-template-columns:1fr}
  .cmd-trigger .cmd-lbl{display:none}
}
@media (prefers-reduced-motion:reduce){
  *,*::before,*::after{animation:none !important;transition:none !important;scroll-behavior:auto !important}
}
@media print{
  .masthead,.controls-wrap,.read-progress,dialog{display:none !important}
  body{background:#fff}
}
"""

JS = """
(function(){
  const DATA = JSON.parse(document.getElementById('guide-data').textContent);
  const LOGOS = JSON.parse(document.getElementById('logos-data').textContent);
  const FICHES = DATA.fiches;
  const BY_ID = Object.fromEntries(FICHES.map(f => [f.id, f]));
  const DOMAINES = DATA.domaines;
  const MOTIFS = DATA.motifs_rejet;
  const PATTERNS = DATA.patterns;
  const ATELIERS = DATA.ateliers;
  const URGENCES = DATA.urgences_si || [];
  const PORT_STATS = DATA.stats_portabilite || {};
  const REDUCED_MOTION = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* --- Theme (respects prefers-color-scheme + persisted choice) --- */
  const root = document.documentElement;
  try {
    const saved = localStorage.getItem('guide-v3-theme');
    if (saved) root.setAttribute('data-theme', saved);
    else if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
      root.setAttribute('data-theme', 'light'); // éditorial clair par défaut
    }
  } catch (e) {}

  const ICON_MOON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M20.5 14.5A8.5 8.5 0 1 1 9.5 3.5a6.8 6.8 0 0 0 11 11z"/></svg>';
  const ICON_SUN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M4.5 12h-2M21.5 12h-2M5.6 5.6l1.4 1.4M17 17l1.4 1.4M18.4 5.6L17 7M7 17l-1.4 1.4"/></svg>';

  const themeBtn = document.getElementById('theme-btn');
  function syncThemeLabel() {
    const dark = root.getAttribute('data-theme') === 'dark';
    themeBtn.innerHTML = (dark ? ICON_SUN : ICON_MOON) + '<span>' + (dark ? 'Clair' : 'Sombre') + '</span>';
    themeBtn.setAttribute('aria-pressed', String(dark));
  }
  syncThemeLabel();
  themeBtn.addEventListener('click', () => {
    const next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    try { localStorage.setItem('guide-v3-theme', next); } catch (e) {}
    syncThemeLabel();
  });

  /* --- Reading progress hairline (passive, GPU transform only) --- */
  const progressBar = document.getElementById('read-progress');
  function updateProgress() {
    const maxScroll = document.documentElement.scrollHeight - window.innerHeight;
    const ratio = maxScroll > 0 ? Math.min(1, Math.max(0, window.scrollY / maxScroll)) : 0;
    progressBar.style.transform = 'scaleX(' + ratio.toFixed(4) + ')';
  }
  window.addEventListener('scroll', updateProgress, { passive: true });
  window.addEventListener('resize', updateProgress, { passive: true });

  /* --- State --- */
  const state = {
    persona: 'cto',       // 'cto' | 'perso' | 'collegues'
    ctoScope: 'brief',    // 'brief' (Top 29) | 'all' (138)
    q: '',
    domaine: 'tous',
    revisions: false,
    revAll: false,
    alertes: false,
    mesLiens: false,
    focus: 'tous',
  };

  let visibleIds = [];
  let currentDrawerIndex = -1;

  function esc(s) {
    return String(s || '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
  }
  function md(s) {
    let out = esc(s);
    out = out.replace(/`([^`]+)`/g, '<code>$1</code>');
    out = out.replace(/\\*\\*(.+?)\\*\\*/g, '<strong>$1</strong>');
    out = out.replace(/(?<!\\*)\\*([^*]+)\\*(?!\\*)/g, '<em>$1</em>');
    return out;
  }

  function plain(s) {
    return String(s || '')
      .replace(/`([^`]+)`/g, '$1')
      .replace(/\\*\\*(.+?)\\*\\*/g, '$1')
      .replace(/(?<!\\*)\\*([^*]+)\\*(?!\\*)/g, '$1');
  }

  function renderLogo(f, sizeClass) {
    const sz = sizeClass ? ' ' + sizeClass : '';
    if (f.logo_id && LOGOS[f.logo_id]) {
      const label = f.logo_vendor ? 'Logo ' + f.logo_vendor : f.nom;
      return '<span class="logo-plate' + sz + '" title="' + esc(label) + '">' + LOGOS[f.logo_id] + '</span>';
    }
    const domCls = 'dom-' + (f.domaine || 'sdlc');
    return '<span class="logo-mono ' + domCls + sz + '" aria-hidden="true">' + esc(f.logo_mono || 'IA') + '</span>';
  }

  function tierFor(f, persona) {
    const a = f.axes;
    if (persona === 'cto') {
      const v = a.clients_gc;
      if (v === 'Adopter/Intégrer') return 1;
      if (v === 'Tester') return 2;
      if (v === "S'inspirer" || v === 'Veille') return 3;
      return 4;
    }
    const v = a.perso_projets;
    if (v === 'Déjà en place' || v === 'Intégrer') return 1;
    if (v === 'À trancher') return 2;
    if (v === "S'inspirer") return 3;
    return 4;
  }

  function verdictTone(val) {
    if (val === 'Adopter/Intégrer' || val === 'Déjà en place' || val === 'Intégrer') return 't-ok';
    if (val === 'Tester' || val === "S'inspirer") return 't-info';
    if (val === 'À trancher' || val === 'Veille') return 't-warn';
    if (val === 'Écarter') return 't-ko';
    return '';
  }

  function shortName(nom) {
    let s = String(nom || '').replace(/^(Blog|Doc|Page|Medium)\\s*:\\s*/i, '')
      .replace(/^(Plugin officiel|Skill officielle|Anthropic —|Meta —)\\s*/i, '')
      .replace(/\\s*\\([^)]*\\)\\s*/g, ' ').trim();
    if (/^[\\w.-]+\\/[\\w.-]+$/.test(s)) s = s.split('/')[1];
    return s;
  }

  function hasActiveFilters() {
    return Boolean(state.q || state.domaine !== 'tous' || state.revisions || state.alertes || state.mesLiens || state.focus !== 'tous');
  }

  function isBriefMode() {
    return state.persona === 'cto' && state.ctoScope === 'brief' && !hasActiveFilters();
  }

  function matchesFilters(f, ignoreRevLimit) {
    if (state.domaine !== 'tous' && f.domaine !== state.domaine) return false;
    if (state.mesLiens && !f.dans_mes_liens) return false;
    if (state.alertes && !(f.alerte || f.conformite.risque === 'bloquant')) return false;
    if (state.revisions && !ignoreRevLimit) {
      if (state.revAll) {
        if (f.ecart_claude !== 'rouge' && f.ecart_claude !== 'orange') return false;
      } else {
        if (f.ecart_claude !== 'rouge') return false;
      }
    }
    if (state.persona === 'perso' && state.focus !== 'tous') {
      if (!f.focus_tags || f.focus_tags.indexOf(state.focus) < 0) return false;
    }
    if (state.q) {
      const hay = (
        f.nom + ' ' + (f.logo_vendor || '') + ' ' + f.resume_court + ' ' + f.a_quoi_ca_sert + ' ' +
        f.en_pratique_perso + ' ' + f.clients_collegues + ' ' +
        f.correction_claude + ' ' + (f.alerte || '') + ' ' +
        f.conformite.licence + ' ' + (f.exception_cto || '') + ' ' + (f.exception_harnais || '') + ' ' +
        (f.projets_cibles || []).join(' ')
      ).toLowerCase();
      if (hay.indexOf(state.q) < 0) return false;
    }
    return true;
  }

  function rowSignals(f) {
    const parts = [];
    const exc = state.persona === 'cto' ? f.exception_cto : f.exception_harnais;
    if (exc) {
      const isCopilotOk = exc === 'Copilot natif';
      const isDangerExc = /Supply-chain|RCE|UE exclue|Preview hors ZDR|cassé|BUSL/i.test(exc);
      const cls = isCopilotOk ? 'sig-copilot' : (isDangerExc ? 'sig-alert' : 'sig-exc');
      parts.push('<span class="sig ' + cls + '" title="Compatibilité ou contrainte entreprise">' + esc(exc) + '</span>');
    }
    const excAlreadyDanger = /Supply-chain|RCE|UE exclue|Preview hors ZDR|cassé|BUSL/i.test(exc || '');
    if (f.alerte && !excAlreadyDanger) {
      const isBlocker = f.conformite.risque === 'bloquant' || Boolean(f.urgence_si) || f.axes.clients_gc === 'Écarter';
      if (isBlocker) {
        parts.push('<span class="sig sig-alert" title="Alerte bloquante sécurité ou licence">Alerte</span>');
      } else {
        parts.push('<span class="sig sig-warn" title="Réglage ou condition de déploiement requis (ex. couper télémétrie, épingler version)">Vigilance</span>');
      }
    } else if (f.ecart_claude === 'rouge' && !f.alerte) {
      parts.push('<span class="sig sig-rev-major" title="Correction majeure par rapport à la veille Claude Code">Révisé</span>');
    }
    return parts.join('');
  }

  function renderRow(f, customDesc) {
    visibleIds.push(f.id);
    const metaBits = [];
    if (f.logo_vendor) metaBits.push(f.logo_vendor);
    metaBits.push(f.dans_mes_liens ? f.vagues.join(' · ') : 'Ajout veille');
    const sub = metaBits.join(' · ');
    const descHtml = md(customDesc || f.resume_court);
    return (
      '<button type="button" class="row-item" data-open-id="' + esc(f.id) + '">' +
        '<span class="row-id">' +
          renderLogo(f) +
          '<span class="row-id-txt">' +
            '<span class="row-name">' + esc(f.nom) + '</span>' +
            '<span class="row-sub">' + esc(sub) + '</span>' +
          '</span>' +
        '</span>' +
        '<span class="row-desc">' + descHtml + '</span>' +
        '<span class="row-signals">' + rowSignals(f) + '</span>' +
        '<span class="row-arrow" aria-hidden="true">→</span>' +
      '</button>'
    );
  }

  function renderByDomain(list) {
    const blocks = [];
    DOMAINES.forEach(d => {
      const items = list.filter(f => f.domaine === d.id);
      if (!items.length) return;
      blocks.push(
        '<div class="domain-group">' +
          '<div class="domain-label"><span>' + esc(d.nom) + '</span><span>' + items.length + '</span></div>' +
          '<div class="list-frame">' + items.map(f => renderRow(f)).join('') + '</div>' +
        '</div>'
      );
    });
    return blocks.join('');
  }

  function renderTier2Perso(list) {
    const tracks = [
      { nom: 'Challengers BMAD à tester concrètement', test: f => f.focus_tags.includes('challenger-bmad') },
      { nom: 'Mémoire centralisée & pilotage multi-agents', test: f => f.focus_tags.includes('memoire-multi-agents') },
      { nom: 'SLM locaux (llama-server / RTX 3050) & fine-tuning', test: f => f.theme === 'slm' },
      { nom: 'RAG, données & évaluations (librarian-bench / eval-dojo)', test: f => f.theme === 'rag' || f.theme === 'evals' },
      { nom: 'Autres pistes techniques à trancher', test: () => true },
    ];
    const used = new Set();
    const blocks = [];
    tracks.forEach(tr => {
      const items = list.filter(f => !used.has(f.id) && tr.test(f));
      if (!items.length) return;
      items.forEach(f => used.add(f.id));
      blocks.push(
        '<div class="domain-group">' +
          '<div class="domain-label"><span>' + esc(tr.nom) + '</span><span>' + items.length + '</span></div>' +
          '<div class="list-frame">' + items.map(f => renderRow(f)).join('') + '</div>' +
        '</div>'
      );
    });
    return blocks.join('');
  }

  function renderPatternsTier(list) {
    if (!list.length) return '';
    const cards = [];
    PATTERNS.forEach(p => {
      const items = list.filter(f => f.pattern_groupe === p.id);
      if (!items.length) return;
      const chips = items.map(f => {
        visibleIds.push(f.id);
        let dot = '';
        if (f.alerte) dot = '<span class="dot-alert" title="Alerte"></span>';
        else if (f.ecart_claude === 'rouge') dot = '<span class="dot-rev" title="Révisé vs Claude Code"></span>';
        return '<button type="button" class="pattern-chip" data-open-id="' + esc(f.id) + '">' + renderLogo(f, 'is-xs') + '<span>' + esc(f.nom) + '</span>' + dot + '</button>';
      }).join('');
      cards.push(
        '<div class="pattern-card">' +
          '<h3>' + esc(p.nom) + '</h3>' +
          '<p>' + esc(p.desc) + '</p>' +
          '<div class="pattern-links">' + chips + '</div>' +
        '</div>'
      );
    });
    return '<div class="patterns-grid">' + cards.join('') + '</div>';
  }

  function renderRejectsTier(list, openByDefault) {
    if (!list.length) return '';
    const blocks = [];
    MOTIFS.forEach(m => {
      const items = list.filter(f => f.motif_rejet === m.id);
      if (!items.length) return;
      const preview = items.slice(0, 5).map(f => shortName(f.nom)).join(', ') + (items.length > 5 ? ' et ' + (items.length - 5) + ' autres' : '');
      const isDanger = m.id === 'securite';
      const rows = items.map(f => renderRow(f, f.raison_rejet)).join('');
      blocks.push(
        '<details class="reject-group' + (isDanger ? ' is-danger' : '') + '"' + (openByDefault ? ' open' : '') + '>' +
          '<summary>' +
            '<span><span class="rej-title">' + esc(m.nom) + '</span><span class="rej-preview">' + esc(preview) + '</span></span>' +
            '<span class="rej-count">' + items.length + '</span>' +
            '<span class="rej-chev" aria-hidden="true">›</span>' +
          '</summary>' +
          '<div class="reject-body">' +
            '<div class="reject-desc">' + esc(m.desc) + '</div>' +
            rows +
          '</div>' +
        '</details>'
      );
    });
    return '<div class="reject-stack">' + blocks.join('') + '</div>';
  }

  function renderExecutiveBento() {
    if (state.persona !== 'cto' || hasActiveFilters()) return '';
    const riskRows = URGENCES.map(u => {
      const f = BY_ID[u.id];
      if (!f) return '';
      visibleIds.push(f.id);
      return (
        '<button type="button" class="risk-row" data-open-id="' + esc(f.id) + '">' +
          renderLogo(f, 'is-sm') +
          '<span>' +
            '<span class="risk-head"><span class="risk-name">' + esc(f.nom) + '</span><span class="risk-tag">' + esc(u.badge) + '</span></span>' +
            '<span class="risk-impact">' + esc(u.impact) + '</span>' +
          '</span>' +
          '<span class="row-arrow" aria-hidden="true">→</span>' +
        '</button>'
      );
    }).join('');

    const total = FICHES.length || 1;
    const pHors = Math.round(((PORT_STATS['hors-harnais'] || 74) / total) * 100);
    const pStd = Math.round(((PORT_STATS['portable-standard'] || 38) / total) * 100);
    const pHooks = Math.round(((PORT_STATS['hooks-partiels'] || 10) / total) * 100);
    const pRest = Math.max(1, 100 - pHors - pStd - pHooks);
    const nAlertTotal = FICHES.filter(f => f.alerte || f.conformite.risque === 'bloquant').length;

    return (
      '<section class="bento-exec" aria-label="Synthèse des risques critiques et portabilité">' +
        '<div class="bento-tile bento-risks">' +
          '<div class="bento-eyebrow"><span>Audit immédiat · Sécurité &amp; Supply-chain</span><span>5 alertes rouges</span></div>' +
          '<h2 class="bento-title">5 outils à vérifier dès cette semaine dans votre SI</h2>' +
          '<p class="bento-lead">Compromissions supply-chain, RCE critiques et changements de licence actifs en 2026 — cliquez sur un outil pour consulter les mesures de remédiation.</p>' +
          '<div class="risk-list">' + riskRows + '</div>' +
        '</div>' +
        '<div class="bento-col">' +
          '<div class="bento-tile bento-dark">' +
            '<div class="bento-eyebrow"><span>Conformité juridique &amp; OSPO</span><span>5 cas d’école</span></div>' +
            '<h2 class="bento-title">Pièges licences UE, non-OSI &amp; ZDR</h2>' +
            '<ul class="trap-list">' +
              '<li><button type="button" class="trap-btn" data-open-id="h3-ncnn-vulkan">MiniMax-H3 (h3-ncnn)</button><span class="trap-why">UE exclue (poids)</span></li>' +
              '<li><button type="button" class="trap-btn" data-open-id="rtk">RTK v1.0+</button><span class="trap-why">Passé BUSL-1.1</span></li>' +
              '<li><button type="button" class="trap-btn" data-open-id="mistral-responses">Mistral Responses</button><span class="trap-why">Preview hors ZDR</span></li>' +
              '<li><button type="button" class="trap-btn" data-open-id="trufflehog">TruffleHog</button><span class="trap-why">AGPL-3.0 + SSRF</span></li>' +
              '<li><button type="button" class="trap-btn" data-open-id="octen">Octen-WebGR</button><span class="trap-why">CC BY-NC (non comm.)</span></li>' +
            '</ul>' +
            '<button type="button" class="bento-cta" id="bento-btn-alerts">Voir les ' + nAlertTotal + ' alertes sécu &amp; licences →</button>' +
          '</div>' +
          '<div class="bento-tile">' +
            '<div class="bento-eyebrow"><span>Portabilité réelle &amp; GitHub Copilot</span><span>' + FICHES.length + ' liens</span></div>' +
            '<div class="port-bar" role="img" aria-label="Répartition de portabilité : 74 hors harnais, 38 portables SKILL.md et MCP, 10 hooks Claude, 16 restreints">' +
              '<span class="port-seg-hors" style="width:' + pHors + '%"></span>' +
              '<span class="port-seg-std" style="width:' + pStd + '%"></span>' +
              '<span class="port-seg-hooks" style="width:' + pHooks + '%"></span>' +
              '<span class="port-seg-rest" style="width:' + pRest + '%"></span>' +
            '</div>' +
            '<div class="port-legend">' +
              '<span><i class="port-dot port-seg-hors"></i>' + (PORT_STATS['hors-harnais'] || 74) + ' hors harnais (SLM, CI, RAG)</span>' +
              '<span><i class="port-dot port-seg-std"></i>' + (PORT_STATS['portable-standard'] || 38) + ' portables SKILL.md / MCP</span>' +
              '<span><i class="port-dot port-seg-hooks"></i>' + (PORT_STATS['hooks-partiels'] || 10) + ' hooks Claude seuls</span>' +
              '<span><i class="port-dot port-seg-rest"></i>' + (PORT_STATS['restreint'] || 16) + ' verrouillés OS / outil</span>' +
            '</div>' +
            '<div class="port-foot"><strong>Signal GitHub Copilot :</strong> les tags à droite signalent explicitement <code>Copilot natif</code>, <code>Copilot cassé</code> ou <code>Hors Copilot</code>. Les hooks ne sont jamais portables entre harnais.</div>' +
          '</div>' +
        '</div>' +
      '</section>'
    );
  }

  function renderRevisionsView(filtered) {
    const majeurs = filtered.filter(f => f.ecart_claude === 'rouge');
    const nuances = filtered.filter(f => f.ecart_claude === 'orange');
    const liste = state.revAll ? majeurs.concat(nuances) : majeurs;
    const toggleBtn =
      '<button type="button" class="btn-link" id="toggle-rev-all">' +
        (state.revAll ? 'Afficher uniquement les ' + majeurs.length + ' écarts majeurs' : 'Inclure aussi les ' + nuances.length + ' nuances / angles morts') +
      '</button>';

    if (!liste.length) {
      return '<div class="empty-state">Aucune révision ne correspond à vos filtres actifs.</div>';
    }

    const rows = liste.map(f => {
      visibleIds.push(f.id);
      const avant = f.avant_claude || (f.ecart_claude === 'rouge' ? 'Divergence majeure détectée à la contre-expertise.' : 'Angle mort / précision ajoutée à la contre-expertise.');
      const badge = f.ecart_claude === 'rouge'
        ? '<span class="sig sig-rev-major">Écart majeur</span>'
        : '<span class="sig sig-rev">Nuance</span>';
      return (
        '<button type="button" class="diff-row" data-open-id="' + esc(f.id) + '">' +
          '<span class="row-id">' +
            renderLogo(f) +
            '<span class="row-id-txt"><span class="row-name">' + esc(f.nom) + '</span><span style="display:inline-block;margin-top:4px">' + badge + '</span></span>' +
          '</span>' +
          '<span class="diff-before">' + md(avant) + '</span>' +
          '<span class="diff-after">' + md(f.correction_claude) + '</span>' +
          '<span class="row-arrow" aria-hidden="true">→</span>' +
        '</button>'
      );
    }).join('');

    return (
      '<section class="tier reveal">' +
        '<div class="tier-header">' +
          '<div class="tier-title-wrap"><span class="tier-num">DIFF</span><h2>Ce que la veille Claude Code avait mal interprété ou manqué</h2></div>' +
          '<div>' + toggleBtn + '</div>' +
        '</div>' +
        '<p class="tier-intro">Vue différentielle rapide pour corriger en quelques minutes ce que tu aurais pu mal retenir des évaluations précédentes. Clique sur n\\'importe quelle ligne pour ouvrir la fiche complète.</p>' +
        '<div class="list-frame">' +
          '<div class="diff-head"><span>Ressource</span><span>Avant (veille Claude Code)</span><span>Après (contre-expertise multi-harnais)</span><span></span></div>' +
          rows +
        '</div>' +
      '</section>'
    );
  }

  function renderColleguesView(filtered) {
    const blocks = [];
    ATELIERS.forEach((at, idx) => {
      const duLot = filtered.filter(f => f.atelier === at.id);
      if (!duLot.length) return;
      const phares = duLot.filter(f => f.axes.collegues === 'Adopter/Intégrer' || f.axes.collegues === 'Tester' || f.alerte);
      const autres = duLot.filter(f => !phares.includes(f));
      const moreHtml = autres.length
        ? '<details class="atelier-more"><summary>Voir aussi ' + autres.length + ' ressources complémentaires / contre-exemples</summary><div class="list-frame" style="margin-top:8px">' + autres.map(f => renderRow(f)).join('') + '</div></details>'
        : '';
      blocks.push(
        '<section class="tier atelier-block reveal" id="at-' + (idx + 1) + '">' +
          '<div class="atelier-head">' +
            '<h3>' + esc(at.nom) + '</h3>' +
            '<span class="atelier-duree">' + esc(at.duree) + ' · ' + duLot.length + ' ressources</span>' +
          '</div>' +
          '<p class="atelier-desc">' + esc(at.desc) + '</p>' +
          (phares.length ? '<div class="list-frame">' + phares.map(f => renderRow(f)).join('') + '</div>' : '') +
          moreHtml +
        '</section>'
      );
    });
    return blocks.join('') || '<div class="empty-state">Aucune ressource ne correspond à ces filtres.</div>';
  }

  let hasAnimatedOnce = false;
  function animateCounters(container) {
    const els = container.querySelectorAll('[data-count]');
    if (REDUCED_MOTION || hasAnimatedOnce) {
      els.forEach(el => { el.textContent = el.dataset.count; });
      return;
    }
    hasAnimatedOnce = true;
    const start = performance.now();
    const duration = 240;
    function step(now) {
      const t = Math.min(1, (now - start) / duration);
      const ease = 1 - Math.pow(1 - t, 3);
      els.forEach(el => {
        const target = parseInt(el.dataset.count, 10) || 0;
        el.textContent = String(Math.round(target * ease));
      });
      if (t < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  function updateHero(baseList) {
    const heroKicker = document.getElementById('hero-kicker');
    const heroTitle = document.getElementById('hero-title');
    const heroSub = document.getElementById('hero-sub');
    const metricsEl = document.getElementById('metrics');
    const jumpEl = document.getElementById('jump-nav');
    const persoChips = document.getElementById('perso-chips');
    const scopeSwitch = document.getElementById('scope-switch');

    persoChips.style.display = state.persona === 'perso' ? 'inline-flex' : 'none';
    scopeSwitch.style.display = state.persona === 'cto' ? 'inline-flex' : 'none';
    document.querySelectorAll('.scope-btn').forEach(b => {
      const active = !hasActiveFilters() && b.dataset.scope === state.ctoScope;
      b.classList.toggle('actif', active);
    });

    const t1 = baseList.filter(f => tierFor(f, state.persona === 'collegues' ? 'cto' : state.persona) === 1).length;
    const t2 = baseList.filter(f => tierFor(f, state.persona === 'collegues' ? 'cto' : state.persona) === 2).length;
    const t4 = baseList.filter(f => tierFor(f, state.persona === 'collegues' ? 'cto' : state.persona) === 4).length;
    const nRev = baseList.filter(f => f.ecart_claude === 'rouge').length;
    const nAlert = baseList.filter(f => f.alerte).length;

    if (state.persona === 'cto') {
      heroKicker.textContent = 'Briefing Directeur Technique · Décembre 2026';
      heroTitle.innerHTML = 'Agents de code &amp; IA&nbsp;: quoi <em>adopter</em>, tester ou bloquer en entreprise';
      heroSub.textContent = 'Arbitrage indépendant de ' + FICHES.length + ' outils, modèles et pratiques audités sur la sécurité supply-chain, les licences UE/OSI, la conformité ZDR/RGPD et la compatibilité réelle (dont GitHub Copilot).';
      metricsEl.innerHTML =
        '<div class="metric"><div class="metric-val" data-count="' + t1 + '">0</div><div class="metric-lbl">Standards prêts à adopter</div></div>' +
        '<div class="metric"><div class="metric-val is-accent" data-count="' + t2 + '">0</div><div class="metric-lbl">Pistes à tester en PoC</div></div>' +
        '<div class="metric"><div class="metric-val is-danger" data-count="' + nAlert + '">0</div><div class="metric-lbl">Alertes sécurité &amp; licences</div></div>' +
        '<div class="metric"><div class="metric-val" data-count="' + nRev + '">0</div><div class="metric-lbl">Écarts majeurs vs Claude Code</div></div>';
      if (isBriefMode()) {
        jumpEl.innerHTML =
          '<a href="#tier-1">01. Standards clés (15)</a>' +
          '<a href="#tier-2">02. PoC prioritaires (8)</a>' +
          '<a href="#tier-4">03. Rejets critiques (6)</a>';
      } else {
        jumpEl.innerHTML =
          '<a href="#tier-1">01. À adopter</a>' +
          '<a href="#tier-2">02. À tester en PoC</a>' +
          '<a href="#tier-3">03. Idées à retenir</a>' +
          '<a href="#tier-4">04. À écarter par motif</a>';
      }
    } else if (state.persona === 'perso') {
      heroKicker.textContent = 'Vue Poste & Projets GitHub · Anaël';
      heroTitle.innerHTML = 'Socle dev, <em>challengers BMAD</em> &amp; mémoire multi-agents';
      heroSub.textContent = 'Synthèse pratique pour Windows 11, tes dépôts GitHub et tes 5 agents (Claude Code, Antigravity, Mistral Vibe, Codex, OpenCode), recalée sur tes 20 tests empiriques T1–T20.';
      metricsEl.innerHTML =
        '<div class="metric"><div class="metric-val" data-count="' + t1 + '">0</div><div class="metric-lbl">En place ou à intégrer</div></div>' +
        '<div class="metric"><div class="metric-val is-accent" data-count="' + t2 + '">0</div><div class="metric-lbl">Chantiers à tester / trancher</div></div>' +
        '<div class="metric"><div class="metric-val" data-count="' + t4 + '">0</div><div class="metric-lbl">Écartés (regroupés par motif)</div></div>' +
        '<div class="metric"><div class="metric-val is-danger" data-count="' + nRev + '">0</div><div class="metric-lbl">Corrigés vs veille Claude Code</div></div>';
      jumpEl.innerHTML =
        '<a href="#tier-1">01. En place / Intégrer</a>' +
        '<a href="#tier-2">02. Chantiers à tester</a>' +
        '<a href="#tier-3">03. Idées à reprendre</a>' +
        '<a href="#tier-4">04. Écartés par motif</a>';
    } else {
      heroKicker.textContent = 'Programme de montée en compétence · 5 Ateliers';
      heroTitle.innerHTML = 'Quoi <em>transmettre</em> aux équipes et collègues consultants';
      heroSub.textContent = 'Cinq ateliers clés-en-main regroupant les flashs sécurité et licences, les patterns durables d\\'architecture agentique, les frameworks AI4SDLC, l\\'évaluation et les SLM souverains.';
      const nCol = baseList.filter(f => f.axes.collegues === 'Adopter/Intégrer' || f.axes.collegues === 'Tester').length;
      metricsEl.innerHTML =
        '<div class="metric"><div class="metric-val" data-count="5">0</div><div class="metric-lbl">Ateliers prêts à animer</div></div>' +
        '<div class="metric"><div class="metric-val is-accent" data-count="' + nCol + '">0</div><div class="metric-lbl">Sujets prioritaires à transmettre</div></div>' +
        '<div class="metric"><div class="metric-val is-danger" data-count="' + nAlert + '">0</div><div class="metric-lbl">Cas réels sécu &amp; licences</div></div>' +
        '<div class="metric"><div class="metric-val" data-count="' + nRev + '">0</div><div class="metric-lbl">Idées reçues corrigées</div></div>';
      jumpEl.innerHTML = ATELIERS.map((a, i) => '<a href="#at-' + (i + 1) + '">Atelier ' + (i + 1) + '</a>').join('');
    }
    animateCounters(metricsEl);
  }

  function render() {
    visibleIds = [];
    const base = FICHES.filter(f => matchesFilters(f, true));
    const filtered = state.revisions ? base : FICHES.filter(f => matchesFilters(f, false));
    updateHero(base);

    const bentoHost = document.getElementById('bento-host');
    bentoHost.innerHTML = renderExecutiveBento();

    const content = document.getElementById('content');
    const filteredActive = hasActiveFilters();
    document.getElementById('btn-reset').style.display = filteredActive ? 'inline' : 'none';
    document.getElementById('jump-nav').style.display = state.revisions ? 'none' : 'flex';

    if (state.revisions) {
      content.innerHTML = renderRevisionsView(base);
      document.getElementById('count-label').textContent = visibleIds.length + ' / ' + FICHES.length;
      const revAllBtn = document.getElementById('toggle-rev-all');
      if (revAllBtn) {
        revAllBtn.addEventListener('click', () => { state.revAll = !state.revAll; render(); });
      }
      bindDynamicEvents();
      updateProgress();
      return;
    }

    if (state.persona === 'collegues') {
      document.getElementById('count-label').textContent = filtered.length + ' / ' + FICHES.length;
      content.innerHTML = renderColleguesView(filtered);
      bindDynamicEvents();
      updateProgress();
      return;
    }

    const brief = isBriefMode();
    const displayList = brief ? filtered.filter(f => f.top_cto) : filtered;
    document.getElementById('count-label').textContent = brief
      ? 'Top ' + displayList.length + ' / ' + FICHES.length
      : filtered.length + ' / ' + FICHES.length;

    if (!displayList.length) {
      content.innerHTML = '<div class="empty-state">Aucune ressource ne correspond à cette combinaison de filtres.</div>';
      bindDynamicEvents();
      updateProgress();
      return;
    }

    const t1 = displayList.filter(f => tierFor(f, state.persona) === 1);
    const t2 = displayList.filter(f => tierFor(f, state.persona) === 2);
    const t3 = displayList.filter(f => tierFor(f, state.persona) === 3);
    const t4 = displayList.filter(f => tierFor(f, state.persona) === 4);

    const isCto = state.persona === 'cto';
    const openRejects = Boolean(state.q || state.alertes);

    let html = '';
    if (t1.length) {
      html +=
        '<section class="tier" id="tier-1">' +
          '<div class="tier-header"><div class="tier-title-wrap"><span class="tier-num">01</span><h2>' +
            (isCto ? (brief ? 'Standards incontournables à adopter' : 'À adopter et standardiser') : 'Déjà en place ou à intégrer') +
          '</h2></div><span class="tier-count">' + t1.length + ' ressources</span></div>' +
          '<p class="tier-intro">' +
            (isCto
              ? 'Standards matures, conformes aux exigences RSSI/OSPO et recommandables dès maintenant en mission.'
              : 'Outils validés pour ton poste Windows 11 ou directement prêts à intégrer dans tes dépôts GitHub.') +
          '</p>' +
          renderByDomain(t1) +
        '</section>';
    }
    if (t2.length) {
      html +=
        '<section class="tier" id="tier-2">' +
          '<div class="tier-header"><div class="tier-title-wrap"><span class="tier-num">02</span><h2>' +
            (isCto ? (brief ? 'PoC prioritaires à encadrer' : 'À approfondir en PoC encadré') : 'À tester et trancher par chantier') +
          '</h2></div><span class="tier-count">' + t2.length + ' ressources</span></div>' +
          '<p class="tier-intro">' +
            (isCto
              ? 'Pistes à fort potentiel nécessitant un essai borné, un arbitrage coût/sécurité ou une condition de déploiement précise.'
              : 'Tes chantiers d\\'expérimentation prioritaires : challengers BMAD, mémoire multi-agents, SLM locaux via llama-server et bancs.') +
          '</p>' +
          (isCto ? renderByDomain(t2) : renderTier2Perso(t2)) +
        '</section>';
    }
    if (t3.length) {
      html +=
        '<section class="tier" id="tier-3">' +
          '<div class="tier-header"><div class="tier-title-wrap"><span class="tier-num">03</span><h2>Idées et patterns à retenir sans installer</h2></div><span class="tier-count">' + t3.length + ' ressources</span></div>' +
          '<p class="tier-intro">Regroupés en 6 principes durables : inutile d\\'installer chaque outil, mais leurs mécanismes valent d\\'être repris. Clique sur un nom pour ouvrir sa fiche.</p>' +
          renderPatternsTier(t3) +
        '</section>';
    }
    if (t4.length) {
      const rejNum = brief ? '03' : '04';
      html +=
        '<section class="tier" id="tier-4">' +
          '<div class="tier-header"><div class="tier-title-wrap"><span class="tier-num">' + rejNum + '</span><h2>' +
            (brief ? 'Rejets critiques et blocages immédiats' : 'À écarter — Regroupés par motif de rejet') +
          '</h2></div><span class="tier-count">' + t4.length + ' ressources</span></div>' +
          '<p class="tier-intro">' +
            (brief
              ? 'Principaux blocages sécurité, supply-chain et licences UE. Passez sur « Registre complet (' + FICHES.length + ') » pour consulter l\\'ensemble des liens écartés par motif.'
              : 'Repliés par défaut pour garder la synthèse digeste. Déplie un motif pour consulter chaque fiche sans troncature.') +
          '</p>' +
          renderRejectsTier(t4, openRejects) +
        '</section>';
    }

    if (brief) {
      html +=
        '<div class="brief-footer">' +
          '<p><strong>Vous consultez la synthèse exécutive (Top ' + displayList.length + ').</strong> Les ' + (FICHES.length - displayList.length) + ' autres liens audités (idées à retenir, veille et rejets complets) sont disponibles en un clic.</p>' +
          '<button type="button" class="btn-primary" id="btn-show-all-cto">Afficher le registre complet (' + FICHES.length + ') →</button>' +
        '</div>';
    }

    content.innerHTML = html;
    bindDynamicEvents();
    updateProgress();
  }

  function bindDynamicEvents() {
    document.querySelectorAll('[data-open-id]').forEach(el => {
      el.addEventListener('click', () => openDrawerById(el.dataset.openId));
    });
    const bentoAlerts = document.getElementById('bento-btn-alerts');
    if (bentoAlerts) {
      bentoAlerts.addEventListener('click', () => {
        state.alertes = true;
        document.getElementById('btn-alert').classList.add('actif');
        render();
        document.querySelector('.controls-wrap').scrollIntoView({ behavior: REDUCED_MOTION ? 'auto' : 'smooth' });
      });
    }
    const showAllCto = document.getElementById('btn-show-all-cto');
    if (showAllCto) {
      showAllCto.addEventListener('click', () => {
        state.ctoScope = 'all';
        render();
        window.scrollTo({ top: 0, behavior: REDUCED_MOTION ? 'auto' : 'smooth' });
      });
    }
  }

  /* --- Drawer (<dialog>) + Copy summary --- */
  const drawer = document.getElementById('detail-drawer');
  const drawerBody = document.getElementById('drawer-body');
  const btnPrev = document.getElementById('drawer-prev');
  const btnNext = document.getElementById('drawer-next');
  const btnCopy = document.getElementById('drawer-copy');
  const posEl = document.getElementById('drawer-pos');
  const extLink = document.getElementById('drawer-ext');
  let activeFiche = null;

  function portHeadlineFor(f) {
    const cat = f.categorie_portabilite || 'portable-standard';
    if (cat === 'hors-harnais') {
      return '<strong>Hors harnais d\\'agent (modèle, CI, lib ou méthode)</strong> — ';
    }
    if (cat === 'hooks-partiels') {
      return '<strong>Skills portables, mais hooks limités à Claude Code</strong> — ';
    }
    if (cat === 'restreint' || f.exception_harnais) {
      return '<strong>Restriction : ' + esc(f.exception_harnais || f.exception_cto || 'Compatibilité limitée') + '</strong> — ';
    }
    return '<strong>Portable 5 agents (SKILL.md / AGENTS.md / MCP)</strong> — ';
  }

  function openDrawerById(id) {
    // Dédupliquer visibleIds tout en gardant l'ordre de lecture
    const uniqueVisible = Array.from(new Set(visibleIds));
    let idx = uniqueVisible.indexOf(id);
    if (idx < 0) {
      visibleIds = FICHES.map(x => x.id);
      idx = visibleIds.indexOf(id);
    } else {
      visibleIds = uniqueVisible;
    }
    currentDrawerIndex = idx >= 0 ? idx : 0;
    const f = BY_ID[id];
    if (!f) return;
    activeFiche = f;

    posEl.textContent = (idx >= 0 ? (idx + 1) + ' / ' + visibleIds.length : '');
    btnPrev.disabled = idx <= 0;
    btnNext.disabled = idx < 0 || idx >= visibleIds.length - 1;
    btnCopy.textContent = 'Copier';
    btnCopy.classList.remove('is-copied');

    if (f.url) {
      extLink.href = f.url;
      extLink.style.display = 'inline-flex';
    } else {
      extLink.style.display = 'none';
    }

    const copilotLine = f.exception_cto && /Copilot/i.test(f.exception_cto)
      ? '<div style="margin-top:6px"><strong>GitHub Copilot :</strong> ' + esc(f.exception_cto) + '</div>'
      : '';

    const projsHtml = (f.projets_cibles && f.projets_cibles.length)
      ? '<div class="drawer-projs">' + f.projets_cibles.map(p => '<span class="proj-tag">' + esc(p) + '</span>').join('') + '</div>'
      : '';

    const alertHtml = f.alerte
      ? '<div class="drawer-alert"><strong>Alerte sécurité / licence (' + esc(f.conformite.licence) + ') :</strong> ' + md(f.alerte) + '</div>'
      : '';

    let diffHtml = '';
    if (f.ecart_claude === 'rouge' || f.ecart_claude === 'orange') {
      const oldTxt = f.avant_claude ? '<div class="old-line"><strong>Avant (Claude Code) :</strong> ' + md(f.avant_claude) + '</div>' : '';
      diffHtml =
        '<div class="drawer-diff">' +
          '<h4>' + (f.ecart_claude === 'rouge' ? 'Correction majeure vs veille Claude Code' : 'Nuance / angle mort vs veille Claude Code') + '</h4>' +
          oldTxt +
          '<div>' + md(f.correction_claude) + '</div>' +
        '</div>';
    } else {
      diffHtml =
        '<div class="drawer-diff is-ok">' +
          '<h4>Veille Claude Code confirmée</h4>' +
          '<div>' + md(f.correction_claude) + '</div>' +
        '</div>';
    }

    const metaItems = [];
    if (f.logo_vendor) metaItems.push(f.logo_vendor);
    metaItems.push(f.vagues.join(' · '));
    metaItems.push('Licence : ' + f.conformite.licence);
    metaItems.push('Preuve : ' + f.preuve);

    drawerBody.innerHTML =
      '<div class="drawer-head">' +
        renderLogo(f, 'is-lg') +
        '<div>' +
          '<h3 class="drawer-title">' + esc(f.nom) + '</h3>' +
          '<div class="drawer-meta">' + metaItems.map(x => '<span>' + esc(x) + '</span>').join('<span>·</span>') + '</div>' +
        '</div>' +
      '</div>' +
      '<div class="drawer-verdicts">' +
        '<div class="v-cell ' + verdictTone(f.axes.clients_gc) + '"><div class="v-cell-lbl">Directeur Technique</div><div class="v-cell-val">' + esc(f.axes.clients_gc) + '</div></div>' +
        '<div class="v-cell ' + verdictTone(f.axes.perso_projets) + '"><div class="v-cell-lbl">Poste &amp; Projets</div><div class="v-cell-val">' + esc(f.axes.perso_projets) + '</div></div>' +
        '<div class="v-cell ' + verdictTone(f.axes.collegues) + '"><div class="v-cell-lbl">Collègues</div><div class="v-cell-val">' + esc(f.axes.collegues) + '</div></div>' +
      '</div>' +
      '<div class="drawer-port">' + portHeadlineFor(f) + md(f.portabilite_note) + copilotLine + '</div>' +
      alertHtml +
      '<div class="drawer-section"><h4>À quoi c\\'est censé servir</h4><p>' + md(f.a_quoi_ca_sert) + '</p></div>' +
      '<div class="drawer-section"><h4>Pour toi en pratique</h4><p>' + md(f.en_pratique_perso) + '</p>' + projsHtml + '</div>' +
      '<div class="drawer-section"><h4>Clients Grands Comptes &amp; Collègues</h4><p>' + md(f.clients_collegues) + '</p></div>' +
      diffHtml;

    drawerBody.scrollTop = 0;
    if (!drawer.open) {
      drawer.showModal();
      drawer.focus({ preventScroll: true });
    }
  }

  btnCopy.addEventListener('click', () => {
    if (!activeFiche) return;
    const f = activeFiche;
    const txt = [
      f.nom + (f.url ? ' — ' + f.url : ''),
      'Verdicts : CTO=' + f.axes.clients_gc + ' | Poste=' + f.axes.perso_projets + ' | Collègues=' + f.axes.collegues,
      'Licence : ' + f.conformite.licence,
      'Rôle : ' + f.resume_court,
      f.alerte ? 'Alerte : ' + f.alerte : '',
    ].filter(Boolean).join('\\n');
    const done = () => {
      btnCopy.textContent = 'Copié ✓';
      btnCopy.classList.add('is-copied');
      setTimeout(() => { btnCopy.textContent = 'Copier'; btnCopy.classList.remove('is-copied'); }, 1500);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(txt).then(done).catch(done);
    } else {
      done();
    }
  });

  btnPrev.addEventListener('click', () => {
    if (currentDrawerIndex > 0) openDrawerById(visibleIds[currentDrawerIndex - 1]);
  });
  btnNext.addEventListener('click', () => {
    if (currentDrawerIndex >= 0 && currentDrawerIndex < visibleIds.length - 1) openDrawerById(visibleIds[currentDrawerIndex + 1]);
  });
  document.getElementById('drawer-close').addEventListener('click', () => drawer.close());
  drawer.addEventListener('click', e => { if (e.target === drawer) drawer.close(); });

  /* --- Command Palette (Ctrl+K / ⌘K) --- */
  const cmdDialog = document.getElementById('cmd-dialog');
  const cmdInput = document.getElementById('cmd-input');
  const cmdResults = document.getElementById('cmd-results');
  let cmdActiveIdx = 0;
  let cmdItems = [];

  function openCmd() {
    cmdInput.value = '';
    renderCmdResults('');
    if (!cmdDialog.open) cmdDialog.showModal();
    cmdInput.focus();
  }

  function renderCmdResults(query) {
    const q = query.trim().toLowerCase();
    cmdItems = [];
    let html = '';

    if (!q) {
      const quickActions = [
        { id: '__act_all', name: 'Afficher le registre complet (' + FICHES.length + ' liens)', desc: 'Basculer hors de la synthèse exécutive', meta: 'Action', fn: () => { state.persona = 'cto'; state.ctoScope = 'all'; syncPersonaBtns(); render(); } },
        { id: '__act_rev', name: 'Ouvrir le diff des 46 révisions vs Claude Code', desc: 'Comparatif Avant → Après de la contre-expertise', meta: 'Vue', fn: () => { state.revisions = true; document.getElementById('btn-rev').classList.add('actif'); render(); } },
        { id: '__act_alert', name: 'Filtrer les alertes sécurité, CVE & licences', desc: 'Afficher uniquement les outils à vigilance ou bloquants', meta: 'Filtre', fn: () => { state.alertes = true; document.getElementById('btn-alert').classList.add('actif'); render(); } },
        { id: '__act_theme', name: 'Basculer le thème clair / sombre', desc: 'Inverser l\\'ambiance visuelle de la page', meta: 'Thème', fn: () => themeBtn.click() },
      ];
      html += '<div class="cmd-group-lbl">Actions rapides</div>';
      quickActions.forEach(a => {
        const i = cmdItems.length;
        cmdItems.push(a);
        html += '<button type="button" class="cmd-item' + (i === 0 ? ' is-active' : '') + '" data-cmd-idx="' + i + '">' +
          '<span class="cmd-item-main"><span class="cmd-item-name">' + esc(a.name) + '</span><span class="cmd-item-desc">' + esc(a.desc) + '</span></span>' +
          '<span class="cmd-item-meta">' + esc(a.meta) + '</span></button>';
      });
    }

    const matches = FICHES.filter(f => {
      if (!q) return f.urgence_si || f.top_cto;
      const hay = (f.nom + ' ' + (f.logo_vendor || '') + ' ' + f.resume_court + ' ' + (f.alerte || '') + ' ' + f.conformite.licence + ' ' + (f.exception_cto || '')).toLowerCase();
      return hay.indexOf(q) >= 0;
    }).slice(0, 14);

    if (matches.length) {
      html += '<div class="cmd-group-lbl">' + (q ? 'Ressources (' + matches.length + ')' : 'Fiches phares CTO') + '</div>';
      matches.forEach(f => {
        const i = cmdItems.length;
        cmdItems.push({ fn: () => openDrawerById(f.id) });
        html += '<button type="button" class="cmd-item' + (i === 0 ? ' is-active' : '') + '" data-cmd-idx="' + i + '">' +
          renderLogo(f, 'is-sm') +
          '<span class="cmd-item-main"><span class="cmd-item-name">' + esc(f.nom) + '</span><span class="cmd-item-desc">' + esc(plain(f.resume_court)) + '</span></span>' +
          '<span class="cmd-item-meta">' + esc(f.axes.clients_gc) + '</span></button>';
      });
    } else {
      html += '<div class="cmd-group-lbl">Aucun résultat pour « ' + esc(query) + ' »</div>';
    }

    cmdActiveIdx = 0;
    cmdResults.innerHTML = html;
    cmdResults.querySelectorAll('[data-cmd-idx]').forEach(btn => {
      btn.addEventListener('click', () => {
        const item = cmdItems[parseInt(btn.dataset.cmdIdx, 10)];
        cmdDialog.close();
        if (item && item.fn) item.fn();
      });
    });
  }

  function highlightCmd(idx) {
    const btns = cmdResults.querySelectorAll('[data-cmd-idx]');
    if (!btns.length) return;
    cmdActiveIdx = (idx + btns.length) % btns.length;
    btns.forEach((b, i) => b.classList.toggle('is-active', i === cmdActiveIdx));
    btns[cmdActiveIdx].scrollIntoView({ block: 'nearest' });
  }

  document.getElementById('cmd-trigger').addEventListener('click', openCmd);
  cmdInput.addEventListener('input', e => renderCmdResults(e.target.value));
  cmdDialog.addEventListener('click', e => { if (e.target === cmdDialog) cmdDialog.close(); });
  cmdDialog.addEventListener('keydown', e => {
    if (e.key === 'ArrowDown') { e.preventDefault(); highlightCmd(cmdActiveIdx + 1); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); highlightCmd(cmdActiveIdx - 1); }
    else if (e.key === 'Enter') {
      e.preventDefault();
      const item = cmdItems[cmdActiveIdx];
      cmdDialog.close();
      if (item && item.fn) item.fn();
    }
  });

  document.addEventListener('keydown', e => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      if (cmdDialog.open) cmdDialog.close();
      else openCmd();
      return;
    }
    if (drawer.open) {
      if (e.key === 'ArrowLeft' && currentDrawerIndex > 0) { e.preventDefault(); openDrawerById(visibleIds[currentDrawerIndex - 1]); }
      if (e.key === 'ArrowRight' && currentDrawerIndex < visibleIds.length - 1) { e.preventDefault(); openDrawerById(visibleIds[currentDrawerIndex + 1]); }
    }
  });

  /* --- Controls bindings --- */
  function syncPersonaBtns() {
    document.querySelectorAll('.persona-btn').forEach(x => {
      const on = x.dataset.persona === state.persona;
      x.classList.toggle('actif', on);
      x.setAttribute('aria-selected', String(on));
    });
  }

  document.querySelectorAll('.persona-btn').forEach(b => {
    b.addEventListener('click', () => {
      state.persona = b.dataset.persona;
      state.revisions = false;
      state.focus = 'tous';
      syncPersonaBtns();
      document.getElementById('btn-rev').classList.remove('actif');
      document.querySelectorAll('[data-focus]').forEach(x => x.classList.remove('actif'));
      render();
    });
  });

  document.querySelectorAll('.scope-btn').forEach(b => {
    b.addEventListener('click', () => {
      state.ctoScope = b.dataset.scope;
      state.revisions = false;
      state.alertes = false;
      state.mesLiens = false;
      state.domaine = 'tous';
      state.q = '';
      document.getElementById('search-input').value = '';
      document.getElementById('domaine-select').value = 'tous';
      [btnRev, btnAlert, btnMes].forEach(x => x.classList.remove('actif'));
      render();
    });
  });

  document.getElementById('search-input').addEventListener('input', e => {
    state.q = e.target.value.trim().toLowerCase();
    render();
  });
  document.getElementById('domaine-select').addEventListener('change', e => {
    state.domaine = e.target.value;
    render();
  });

  const btnRev = document.getElementById('btn-rev');
  btnRev.addEventListener('click', () => {
    state.revisions = !state.revisions;
    btnRev.classList.toggle('actif', state.revisions);
    render();
  });
  const btnAlert = document.getElementById('btn-alert');
  btnAlert.addEventListener('click', () => {
    state.alertes = !state.alertes;
    btnAlert.classList.toggle('actif', state.alertes);
    render();
  });
  const btnMes = document.getElementById('btn-mes-liens');
  btnMes.addEventListener('click', () => {
    state.mesLiens = !state.mesLiens;
    btnMes.classList.toggle('actif', state.mesLiens);
    render();
  });

  document.querySelectorAll('[data-focus]').forEach(b => {
    b.addEventListener('click', () => {
      const val = b.dataset.focus;
      state.focus = state.focus === val ? 'tous' : val;
      document.querySelectorAll('[data-focus]').forEach(x => x.classList.toggle('actif', x.dataset.focus === state.focus));
      render();
    });
  });

  document.getElementById('btn-reset').addEventListener('click', () => {
    state.q = '';
    state.domaine = 'tous';
    state.revisions = false;
    state.revAll = false;
    state.alertes = false;
    state.mesLiens = false;
    state.focus = 'tous';
    document.getElementById('search-input').value = '';
    document.getElementById('domaine-select').value = 'tous';
    [btnRev, btnAlert, btnMes].forEach(x => x.classList.remove('actif'));
    document.querySelectorAll('[data-focus]').forEach(x => x.classList.remove('actif'));
    render();
  });

  render();
})();
"""


def generer(chemin_entree: Path, chemin_sortie: Path) -> None:
    data = json.loads(chemin_entree.read_text(encoding="utf-8"))
    nb_total = len(data["fiches"])
    nb_mes_liens = sum(1 for f in data["fiches"] if f["dans_mes_liens"])
    nb_rev = sum(1 for f in data["fiches"] if f["ecart_claude"] == "rouge")
    nb_bmad = sum(1 for f in data["fiches"] if "challenger-bmad" in f.get("focus_tags", []))
    nb_mem = sum(1 for f in data["fiches"] if "memoire-multi-agents" in f.get("focus_tags", []))
    nb_top = sum(1 for f in data["fiches"] if f.get("top_cto"))

    # Vérifier qu'aucun logo_id référencé ne manque dans LOGOS_SVG
    manquants = sorted({f["logo_id"] for f in data["fiches"] if f.get("logo_id") and f["logo_id"] not in LOGOS_SVG})
    if manquants:
        raise ValueError(f"Logos SVG manquants dans LOGOS_SVG : {manquants}")

    options_domaine = '<option value="tous">Tous les domaines</option>' + "".join(
        f'<option value="{d["id"]}">{d["nom"]}</option>' for d in data["domaines"]
    )

    json_safe = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    logos_safe = json.dumps(LOGOS_SVG, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    page = f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Veille IA &amp; Agents de Code — Synthèse décisionnelle (Déc. 2026)</title>
<meta name="description" content="Synthèse décisionnelle de {nb_total} outils, modèles et pratiques d'agents de code : risques critiques SI, standards à adopter, PoC et pièges licences.">
<style>{CSS}</style>
</head>
<body>

<div class="read-progress" id="read-progress" aria-hidden="true"></div>

<header class="masthead">
  <div class="masthead-inner">
    <div class="brand">
      <span class="brand-mark" aria-hidden="true">V</span>
      <span>Veille Agents</span>
      <span class="brand-date">· Déc. 2026</span>
    </div>
    <div class="persona-switch" role="tablist" aria-label="Choisir le point de vue">
      <button type="button" class="persona-btn actif" data-persona="cto" role="tab" aria-selected="true">Directeur Technique</button>
      <button type="button" class="persona-btn" data-persona="perso" role="tab" aria-selected="false">Poste &amp; Projets</button>
      <button type="button" class="persona-btn" data-persona="collegues" role="tab" aria-selected="false">Formation Collègues</button>
    </div>
    <div class="masthead-actions">
      <button type="button" class="cmd-trigger" id="cmd-trigger" title="Ouvrir la recherche rapide (Ctrl+K)">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
        <span class="cmd-lbl">Accès rapide</span>
        <span class="kbd">Ctrl K</span>
      </button>
      <button type="button" class="theme-btn" id="theme-btn" aria-pressed="false"></button>
    </div>
  </div>
</header>

<main class="container">
  <section class="hero">
    <div class="kicker-row">
      <div class="kicker" id="hero-kicker">Briefing Directeur Technique · Décembre 2026</div>
      <span class="kicker-rule" aria-hidden="true"></span>
    </div>
    <h1 id="hero-title">Agents de code &amp; IA&nbsp;: quoi <em>adopter</em>, tester ou bloquer en entreprise</h1>
    <p class="hero-sub" id="hero-sub">Arbitrage indépendant de {nb_total} outils, modèles et pratiques audités sur la sécurité supply-chain, les licences UE/OSI, la conformité ZDR/RGPD et la compatibilité réelle (dont GitHub Copilot).</p>
    <div class="metrics" id="metrics"></div>
  </section>

  <div id="bento-host"></div>

  <div class="controls-wrap">
    <div class="controls">
      <input type="search" class="search-input" id="search-input" placeholder="Filtrer parmi les {nb_total} outils, éditeurs, CVE, licences…" aria-label="Rechercher dans les {nb_total} liens">
      <select class="select-clean" id="domaine-select" aria-label="Filtrer par domaine">{options_domaine}</select>
      <button type="button" class="chip-toggle chip-rev" id="btn-rev">Révisions Claude Code ({nb_rev})</button>
      <button type="button" class="chip-toggle chip-alert" id="btn-alert">Alertes sécu / licences</button>
      <button type="button" class="chip-toggle" id="btn-mes-liens">Mes liens ({nb_mes_liens})</button>
      <span id="perso-chips" style="display:none;gap:8px;flex-wrap:wrap">
        <button type="button" class="chip-toggle" data-focus="challenger-bmad">Challengers BMAD ({nb_bmad})</button>
        <button type="button" class="chip-toggle" data-focus="memoire-multi-agents">Mémoire multi-agents ({nb_mem})</button>
      </span>
      <div class="controls-meta">
        <span id="count-label">Top {nb_top} / {nb_total}</span>
        <button type="button" class="btn-link" id="btn-reset" style="display:none">Réinitialiser</button>
      </div>
    </div>
    <div class="subbar">
      <div class="scope-switch" id="scope-switch" role="group" aria-label="Périmètre d'affichage CTO">
        <button type="button" class="scope-btn actif" data-scope="brief">Synthèse CTO (Top {nb_top})</button>
        <button type="button" class="scope-btn" data-scope="all">Registre complet ({nb_total})</button>
      </div>
      <nav class="jump-nav" id="jump-nav" aria-label="Aller à une section"></nav>
    </div>
  </div>

  <div id="content">
    <noscript><p>Activez JavaScript pour naviguer dans les vues interactives et ouvrir les fiches détaillées.</p></noscript>
  </div>
</main>

<dialog class="drawer" id="detail-drawer" tabindex="-1" aria-label="Fiche détaillée">
  <div class="drawer-shell">
    <div class="drawer-top">
      <div class="drawer-nav">
        <button type="button" class="icon-btn" id="drawer-prev" title="Fiche précédente (←)">←</button>
        <button type="button" class="icon-btn" id="drawer-next" title="Fiche suivante (→)">→</button>
        <span class="drawer-pos" id="drawer-pos"></span>
      </div>
      <div class="drawer-nav">
        <button type="button" class="icon-btn" id="drawer-copy" title="Copier la synthèse et le lien">Copier</button>
        <a class="btn-ext" id="drawer-ext" href="#" target="_blank" rel="noopener">Source ↗</a>
        <button type="button" class="icon-btn" id="drawer-close" title="Fermer (Échap)">Fermer</button>
      </div>
    </div>
    <div class="drawer-body" id="drawer-body"></div>
  </div>
</dialog>

<dialog class="cmd-dialog" id="cmd-dialog" aria-label="Palette de recherche rapide">
  <div class="cmd-top">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
    <input type="search" class="cmd-input" id="cmd-input" placeholder="Chercher parmi les {nb_total} outils, éditeurs, CVE, licences…" autocomplete="off">
    <span class="kbd">Échap</span>
  </div>
  <div class="cmd-results" id="cmd-results"></div>
  <div class="cmd-foot">
    <span>↑↓ naviguer · Entrée ouvrir</span>
    <span>{nb_total} ressources indexées hors ligne</span>
  </div>
</dialog>

<script type="application/json" id="guide-data">{json_safe}</script>
<script type="application/json" id="logos-data">{logos_safe}</script>
<script>{JS}</script>
</body>
</html>"""

    chemin_sortie.write_text(page, encoding="utf-8")
    nb_logos = len(LOGOS_SVG)
    print(f"{chemin_sortie} : {len(page) // 1024} Ko, {nb_total} fiches ({nb_logos} logos SVG, Top {nb_top} CTO, {nb_rev} écarts majeurs)")


def main() -> None:
    reconf = getattr(sys.stdout, "reconfigure", None)
    if reconf:
        reconf(encoding="utf-8")
    sortie = Path(sys.argv[1]) if len(sys.argv) > 1 else SORTIE_DEFAUT
    generer(ENTREE_DEFAUT, sortie)


if __name__ == "__main__":
    main()
