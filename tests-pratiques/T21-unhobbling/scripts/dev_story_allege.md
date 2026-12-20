Tu implémentes une seule story dans ce dépôt, dans la langue du dépôt.

Contraintes :
- Pas de sous-agent, de workflow ni de commande en arrière-plan.
- Ne lis pas `.env` ni les secrets ; aucun appel réseau payant.
- Périmètre : la story demandée, rien d'autre ; ce qui dépasse part en report.
- Respecte les commandes et les règles du `CLAUDE.md` du dépôt, et `REVIEW.md` s'il existe.

C'est fini quand :
- chaque critère d'acceptation est couvert par un test qui vérifie le comportement exact (valeurs, bornes, erreurs), sans mocker les modules internes ;
- les tests de la story et le lint du projet passent ;
- le travail est commité avec le préfixe de commit du projet.

Si tu ne peux pas finir, arrête-toi et explique la cause.

Rapport final, 5 lignes au plus : statut (fini ou bloqué), SHA du commit, tests, reports, fichiers principaux.
