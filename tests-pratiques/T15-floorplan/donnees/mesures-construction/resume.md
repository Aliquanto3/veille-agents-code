# Coût des agents : wavestack

Sortie réestimée à 2.2 caractères par token (réflexion masquée non comptée).

| Périmètre | Agents | Coût | Écriture | Lecture | Sortie | Expirations | Coût avec l'autre TTL |
|---|---|---|---|---|---|---|---|
| Sessions principales | 1 | 1.04 $ | 45% | 28% | 27% | 0 | 1.22 $ |
| Sous-agents | 4 | 0.70 $ | 42% | 7% | 51% | 0 | 0.87 $ |

## Contexte du premier appel des sous-agents, par jour (médiane)

| Jour | Sous-agents | Premier contexte médian | Pic médian |
|---|---|---|---|
| 2026-11-03 | 4 | 18.2 k | 47 k |

## Impact environnemental (ImpactIA, expérimental)

Estimation en fourchette min-max, mix électrique USA, méthode ImpactIA **expérimentale**, d'après la PR [EcoLogits #259](https://github.com/mlco2/ecologits/pull/259) non fusionnée (docs/impact-input-impactia.md), sur les données [EcoLogits](https://ecologits.ai/latest/methodology/llm_inference/) du 2026-10-14.

| Périmètre | Énergie | GWP (usage + fabrication) | Eau |
|---|---|---|---|
| Sessions principales | 72.3-162.5 Wh | 35.4-80.6 gCO2e | 0.24-0.65 L |
| Sous-agents | 62.8-111.5 Wh | 30.5-54.2 gCO2e | 0.20-0.45 L |
| Total | 135.1-274.0 Wh | 65.9-134.8 gCO2e | 0.44-1.10 L |

| Modèle | Part du GWP (moyenne min-max) | GWP |
|---|---|---|
| opus | 58% | 35.4-80.6 gCO2e |
| sonnet | 40% | 29.2-50.5 gCO2e |
| haiku | 3% | 1.4-3.8 gCO2e |

Mises en garde :

- L'entrée compte par la durée de prefill (serveur, réseau, fabrication ; pas l'énergie GPU, que la PR ne modélise pas). Lecture du cache : 0 en borne basse (le KV cache n'est pas recalculé), prefill complet en borne haute ; la fourchette porte donc surtout cette incertitude. `--methode ecologits` : sortie seule, comme EcoLogits.
- La réflexion masquée n'est pas dans les tokens comptés : l'estimation est une borne basse.
- Les paramètres des modèles Anthropic ne sont pas publiés ; EcoLogits les estime et le signale (avertissement « architecture non publiée »), d'où la fourchette. Latence : formule de repli ML.ENERGY (pas de mesure).
- Mix électrique USA (USA : choix d'EcoLogits pour Anthropic) ; changez-le avec `--mix`. La fabrication du matériel est incluse dans le GWP, pas dans l'eau.
