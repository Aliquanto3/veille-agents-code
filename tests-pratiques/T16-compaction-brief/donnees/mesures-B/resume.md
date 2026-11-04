# Coût des agents : B

Sortie réestimée à 2.2 caractères par token (réflexion masquée non comptée).

| Périmètre | Agents | Coût | Écriture | Lecture | Sortie | Expirations | Coût avec l'autre TTL |
|---|---|---|---|---|---|---|---|
| Sessions principales | 4 | 1.40 $ | 46% | 11% | 43% | 0 | 1.30 $ |
| Sous-agents | 14 | 3.70 $ | 30% | 20% | 51% | 0 | 4.36 $ |

## Contexte du premier appel des sous-agents, par jour (médiane)

| Jour | Sous-agents | Premier contexte médian | Pic médian |
|---|---|---|---|
| 2026-11-04 | 14 | 8.2 k | 64 k |

## Impact environnemental (ImpactIA, expérimental)

Estimation en fourchette min-max, mix électrique USA, méthode ImpactIA **expérimentale**, d'après la PR [EcoLogits #259](https://github.com/mlco2/ecologits/pull/259) non fusionnée (docs/impact-input-impactia.md), sur les données [EcoLogits](https://ecologits.ai/latest/methodology/llm_inference/) du 2026-10-14.

| Périmètre | Énergie | GWP (usage + fabrication) | Eau |
|---|---|---|---|
| Sessions principales | 153.6-322.0 Wh | 75.0-157.3 gCO2e | 0.50-1.29 L |
| Sous-agents | 333.0-607.2 Wh | 161.9-297.4 gCO2e | 1.08-2.43 L |
| Total | 486.5-929.2 Wh | 236.9-454.7 gCO2e | 1.58-3.72 L |

| Modèle | Part du GWP (moyenne min-max) | GWP |
|---|---|---|
| sonnet | 64% | 156.8-282.5 gCO2e |
| opus | 34% | 75.0-157.3 gCO2e |
| haiku | 3% | 5.1-14.9 gCO2e |

Mises en garde :

- L'entrée compte par la durée de prefill (serveur, réseau, fabrication ; pas l'énergie GPU, que la PR ne modélise pas). Lecture du cache : 0 en borne basse (le KV cache n'est pas recalculé), prefill complet en borne haute ; la fourchette porte donc surtout cette incertitude. `--methode ecologits` : sortie seule, comme EcoLogits.
- La réflexion masquée n'est pas dans les tokens comptés : l'estimation est une borne basse.
- Les paramètres des modèles Anthropic ne sont pas publiés ; EcoLogits les estime et le signale (avertissement « architecture non publiée »), d'où la fourchette. Latence : formule de repli ML.ENERGY (pas de mesure).
- Mix électrique USA (USA : choix d'EcoLogits pour Anthropic) ; changez-le avec `--mix`. La fabrication du matériel est incluse dans le GWP, pas dans l'eau.
