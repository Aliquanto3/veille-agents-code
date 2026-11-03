# Coût des agents : wavestack

Sortie réestimée à 2.2 caractères par token (réflexion masquée non comptée).

| Périmètre | Agents | Coût | Écriture | Lecture | Sortie | Expirations | Coût avec l'autre TTL |
|---|---|---|---|---|---|---|---|
| Sessions principales | 45 | 3.99 $ | 49% | 29% | 22% | 0 | 3.62 $ |
| Sous-agents | 24 | 0.74 $ | 43% | 7% | 49% | 0 | 0.93 $ |

## Contexte du premier appel des sous-agents, par jour (médiane)

| Jour | Sous-agents | Premier contexte médian | Pic médian |
|---|---|---|---|
| 2026-11-03 | 24 | 6.7 k | 12 k |

## Impact environnemental (ImpactIA, expérimental)

Estimation en fourchette min-max, mix électrique USA, méthode ImpactIA **expérimentale**, d'après la PR [EcoLogits #259](https://github.com/mlco2/ecologits/pull/259) non fusionnée (docs/impact-input-impactia.md), sur les données [EcoLogits](https://ecologits.ai/latest/methodology/llm_inference/) du 2026-10-14.

| Périmètre | Énergie | GWP (usage + fabrication) | Eau |
|---|---|---|---|
| Sessions principales | 226.4-521.3 Wh | 110.7-260.0 gCO2e | 0.74-2.09 L |
| Sous-agents | 64.5-116.7 Wh | 31.4-56.8 gCO2e | 0.21-0.47 L |
| Total | 290.9-638.0 Wh | 142.1-316.8 gCO2e | 0.95-2.56 L |

| Modèle | Part du GWP (moyenne min-max) | GWP |
|---|---|---|
| opus | 81% | 110.7-260.0 gCO2e |
| sonnet | 17% | 29.2-50.5 gCO2e |
| haiku | 2% | 2.2-6.3 gCO2e |

Mises en garde :

- L'entrée compte par la durée de prefill (serveur, réseau, fabrication ; pas l'énergie GPU, que la PR ne modélise pas). Lecture du cache : 0 en borne basse (le KV cache n'est pas recalculé), prefill complet en borne haute ; la fourchette porte donc surtout cette incertitude. `--methode ecologits` : sortie seule, comme EcoLogits.
- La réflexion masquée n'est pas dans les tokens comptés : l'estimation est une borne basse.
- Les paramètres des modèles Anthropic ne sont pas publiés ; EcoLogits les estime et le signale (avertissement « architecture non publiée »), d'où la fourchette. Latence : formule de repli ML.ENERGY (pas de mesure).
- Mix électrique USA (USA : choix d'EcoLogits pour Anthropic) ; changez-le avec `--mix`. La fabrication du matériel est incluse dans le GWP, pas dans l'eau.
