# Coût des agents : A

Sortie réestimée à 2.2 caractères par token (réflexion masquée non comptée).

| Périmètre | Agents | Coût | Écriture | Lecture | Sortie | Expirations | Coût avec l'autre TTL |
|---|---|---|---|---|---|---|---|
| Sessions principales | 2 | 0.72 $ | 40% | 16% | 44% | 0 | 0.88 $ |
| Sous-agents | 15 | 3.84 $ | 31% | 23% | 46% | 0 | 4.55 $ |

## Contexte du premier appel des sous-agents, par jour (médiane)

| Jour | Sous-agents | Premier contexte médian | Pic médian |
|---|---|---|---|
| 2026-11-04 | 15 | 8.1 k | 50 k |

## Alerte de dérapage (plus de 2 x la médiane d'appels du même type)

Information seulement : aucune coupure (une story coupée doit être reprise, et les plus longues sont souvent les plus difficiles).

| Type | Session | Agent | Appels | Médiane du type | Coût | Description |
|---|---|---|---|---|---|---|
| reviewer | 7740e9e2 | 997f4849 | 20 | 8 | 0.33 $ | Review 2.1 pass 1 |

## Impact environnemental (ImpactIA, expérimental)

Estimation en fourchette min-max, mix électrique USA, méthode ImpactIA **expérimentale**, d'après la PR [EcoLogits #259](https://github.com/mlco2/ecologits/pull/259) non fusionnée (docs/impact-input-impactia.md), sur les données [EcoLogits](https://ecologits.ai/latest/methodology/llm_inference/) du 2026-10-14.

| Périmètre | Énergie | GWP (usage + fabrication) | Eau |
|---|---|---|---|
| Sessions principales | 80.0-169.6 Wh | 39.1-83.1 gCO2e | 0.26-0.68 L |
| Sous-agents | 309.5-571.4 Wh | 150.5-280.9 gCO2e | 1.01-2.29 L |
| Total | 389.4-741.0 Wh | 189.6-364.0 gCO2e | 1.27-2.97 L |

| Modèle | Part du GWP (moyenne min-max) | GWP |
|---|---|---|
| sonnet | 75% | 146.7-270.0 gCO2e |
| opus | 22% | 39.0-83.1 gCO2e |
| haiku | 3% | 3.8-10.9 gCO2e |

Mises en garde :

- L'entrée compte par la durée de prefill (serveur, réseau, fabrication ; pas l'énergie GPU, que la PR ne modélise pas). Lecture du cache : 0 en borne basse (le KV cache n'est pas recalculé), prefill complet en borne haute ; la fourchette porte donc surtout cette incertitude. `--methode ecologits` : sortie seule, comme EcoLogits.
- La réflexion masquée n'est pas dans les tokens comptés : l'estimation est une borne basse.
- Les paramètres des modèles Anthropic ne sont pas publiés ; EcoLogits les estime et le signale (avertissement « architecture non publiée »), d'où la fourchette. Latence : formule de repli ML.ENERGY (pas de mesure).
- Mix électrique USA (USA : choix d'EcoLogits pour Anthropic) ; changez-le avec `--mix`. La fabrication du matériel est incluse dans le GWP, pas dans l'eau.
