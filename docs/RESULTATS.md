# Résultats — calculs sur le snapshot officiel

Généré par `scripts/render_findings.py` à partir de `reports/`. Lire aussi METHODOLOGIE.md. Taux en proportions dans les CSV, pourcentages dans le texte. Les tests sont exploratoires ; aucune estimation causale.

## Qualité et KPI

- Sessions : **12,330** ; sessions avec achat : **1,908**.
- Conversion : **15.47%**, IC Wilson 95 % **[14.85% ; 16.12%]**.
- Manquants : 0. Lignes identiques au-delà de la première : **125**, conservées.
- Mois réellement observés : Aug, Dec, Feb, Jul, June, Mar, May, Nov, Oct, Sep. Les mois absents ne sont pas imputés à zéro.

Sensibilité descriptive si les doublons exacts étaient retirés : 12,205 sessions et conversion 15.63%, contre 15.47% dans l’analyse principale. Cela ne prouve pas qu’il faut les supprimer ; le choix principal conserve l’unité livrée par UCI.

| VisitorType | sessions | purchases | conversion | ci_low | ci_high |
| --- | --- | --- | --- | --- | --- |
| New_Visitor | 1694 | 422 | 0.249115 | 0.229102 | 0.270262 |
| Other | 85 | 16 | 0.188235 | 0.119321 | 0.28411 |
| Returning_Visitor | 10551 | 1470 | 0.139323 | 0.132847 | 0.146062 |

Nouveaux moins récurrents : **10.98 points**, IC Newcombe 95 % **[8.87 ; 13.19]**. Différence descriptive non ajustée ; pas un effet de fidélité. Les autres catégories et les petits groupes ne sont pas extrapolés.

## Associations exploratoires

| variable | chi2 | dof | p | p_holm | cramers_v | min_expected | cells_expected_lt5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VisitorType | 135.252 | 2 | 4.2699e-30 | 8.53981e-30 | 0.104735 | 13.1533 | 0 |
| Weekend | 10.5818 | 1 | 0.00114204 | 0.00114204 | 0.0292954 | 443.807 | 0 |
| Month | 384.935 | 9 | 2.23879e-77 | 6.71636e-77 | 0.17669 | 28.473 | 0 |

Effectifs attendus vérifiés ; Holm s’applique aux trois tests. Les valeurs de V et les écarts de taux sont plus utiles qu’un simple seuil de p-value. Données non randomisées, composition et saison confondues.

## Modèle à l’entrée de session

Entraînement **9,855** sessions, test **2,475** ; séparation par profils identiques, seed 42. Variables et hyperparamètres fixés, pas d’optimisation sur test. PageValues et navigation finale exclues.

| Mesure test | Logistique | Référence constante |
| --- | --- | --- |
| AP (average precision) | 0.2668 | 0.1483 |
| Brier (plus faible préférable) | 0.1189 | 0.1264 |
| Accuracy, seuil 0,5 | 0.8533 | 0.8517 |

ROC-AUC : 0.7014. Précision : 1.0000 ; rappel : 0.0109. Matrice [TN FP ; FN TP] : `[[2108, 0], [363, 4]]`. IC bootstrap 95 % AP, modèle figé : [0.2351 ; 0.3057], 500 tirages. La capacité de classement ne suffit pas à justifier une intervention ni une utilisation en production. Le seuil 0,5 produit peu de positifs ; ne pas le régler sur ce test. Aucune calibration en production démontrée.

La précision de 100 % repose sur seulement quatre prédictions positives, sur 367 achats du test : elle ne démontre pas une fiabilité générale. Une modalité de navigateur (`9`) apparaît dans une seule session du test mais pas dans l’entraînement ; l’encodeur l’accepte comme vecteur nul (référence). Cette limite est enregistrée dans `unseen_test_categories` et n’a entraîné aucun réajustement sur test.

### GLM réduit interprétable sur entraînement

Convergence : True. Références : Returning_Visitor, May, semaine. OR et IC robustes HC3, non pénalisés, exploratoires ; modèle distinct de celui évalué ci-dessus.

| term | odds_ratio | ci_low | ci_high | p_exploratory |
| --- | --- | --- | --- | --- |
| Intercept | 0.114096 | 0.101062 | 0.128812 | 1.89919e-269 |
| Weekend[T.True] | 1.04313 | 0.914943 | 1.18928 | 0.527918 |
| C(VisitorType, Treatment(reference="Returning_Visitor"))[T.New_Visitor] | 2.05986 | 1.78461 | 2.37756 | 5.38105e-23 |
| C(VisitorType, Treatment(reference="Returning_Visitor"))[T.Other] | 1.67156 | 0.851952 | 3.27967 | 0.135169 |
| C(Month, Treatment(reference="May"))[T.Aug] | 1.78057 | 1.32455 | 2.39358 | 0.000132371 |
| C(Month, Treatment(reference="May"))[T.Dec] | 1.04093 | 0.851044 | 1.27318 | 0.696264 |
| C(Month, Treatment(reference="May"))[T.Feb] | 0.175352 | 0.0555487 | 0.553538 | 0.00299407 |
| C(Month, Treatment(reference="May"))[T.Jul] | 1.36714 | 0.995188 | 1.87811 | 0.053583 |
| C(Month, Treatment(reference="May"))[T.June] | 0.799281 | 0.506061 | 1.2624 | 0.336677 |
| C(Month, Treatment(reference="May"))[T.Mar] | 0.874224 | 0.711767 | 1.07376 | 0.200026 |
| C(Month, Treatment(reference="May"))[T.Nov] | 2.6238 | 2.2525 | 3.05632 | 2.93619e-35 |
| C(Month, Treatment(reference="May"))[T.Oct] | 1.97539 | 1.52078 | 2.5659 | 3.36833e-07 |
| C(Month, Treatment(reference="May"))[T.Sep] | 1.74179 | 1.29561 | 2.34164 | 0.0002377 |

Autres covariables incluses égales, un OR compare les odds à la référence. L’intercept décrit le profil de référence. Ajustement limité à trois variables, facteurs omis possibles ; les coefficients ne sont pas des effets d’intervention. Les catégories rares ont une incertitude plus grande. Pas de décision métier sur une p-value isolée.

Lecture de deux résultats : nouveaux contre récurrents, OR **2.06** (IC 1.78–2.38). Week-end contre semaine, OR **1.04** (IC 0.91–1.19) : après ajustement pour mois et type de visiteur dans le GLM d’entraînement, l’IC inclut 1. Ce contraste avec le chi-deux brut illustre les différences d’ajustement et d’échantillon ; ce n’est ni une preuve d’absence d’effet ni une preuve de causalité.

## Trois recommandations et protocoles futurs

Ces pistes ne promettent aucun gain. Leur faisabilité dépend d’une instrumentation et d’un trafic réels, absents du dataset. Prioriser après recherche utilisateur et estimation des coûts.

### Aide au choix produit

Observation : les taux par quartile de durée produit vont de 4.64% à 23.68%. Durée finale et achat sont liés mais l’ordre causal est inconnu ; un achat peut allonger la session. Hypothèse de coûts de recherche, non mesurée. Tester un comparateur clair ou une synthèse des caractéristiques sur les pages éligibles, contre l’expérience actuelle. Définir l’éligibilité avant exposition ; affecter le visiteur aléatoirement dès son premier accès éligible. Ne pas cibler rétrospectivement selon la durée totale.

### Reprise de navigation pour les récurrents

Observation : nouveaux 24.91% contre récurrents 13.93%, différence non ajustée 10.98 points. La majorité des sessions récurrentes peut rendre ce segment pertinent malgré une conversion plus faible. Hypothèse : réduire les coûts de reprise grâce aux produits récemment vus, sans affirmer que les habitudes expliquent les écarts. Sur les visiteurs récurrents reconnus avant exposition, tester un module de reprise contre l’expérience actuelle. Affectation stable par visiteur. La demande, le trafic et les intentions diffèrent entre groupes ; on ne peut pas convertir les récurrents en « nouveaux » comme traitement.

### Clarté de livraison en période active

Observation : novembre compte 2,998 sessions avec une conversion de 25.35%. Les mois sont associés à Revenue dans l’analyse exploratoire ; promotions et mix de trafic peuvent l’expliquer. Hypothèse : des délais plus lisibles réduisent une incertitude avant achat. Tester une présentation accessible des frais et délais, sans urgence artificielle, contre la version actuelle ; randomiser simultanément, bloquer par période et device si collecté. Ne pas comparer simplement avant/après novembre.

### Plan de mesure commun à préenregistrer

Unité de randomisation : visiteur pseudonymisé avec affectation persistante, consentement et politique de conservation adaptés. Analyse en intention de traiter sur tous les visiteurs éligibles affectés ; conversion binaire dans une fenêtre de 7 jours, une contribution par visiteur. La conversion par session du dataset sert seulement de repère : valider la baseline par visiteur sur le produit réel. A/A et contrôle de déséquilibre d’allocation avant lecture des effets ; instrumentation identique entre bras.

KPI principal : différence de conversion absolue, avec IC à 95 %. Garde-fous : latence, erreurs, remboursements, plaintes et accessibilité. Seuils opérationnels à fixer avec l’équipe avant lancement, aucune valeur inventée ici. Un seul KPI principal par expérience ; analyses de segments secondaires clairement exploratoires. Si les trois traitements sont testés simultanément comme famille de décisions, prévoir correction de multiplicité ou plan hiérarchique et recalculer la taille.

**Exemple de dimensionnement, hypothèse de planification et non résultat :** baseline historique par session 15.47%, MDE absolu +2 points, alpha bilatéral 5 %, puissance 80 %, allocation 1:1, approximation normale via Cohen h : environ **5,396 unités par bras**. Ce chiffre suppose observations indépendantes, baseline transférable et critère binaire ; refaire le calcul par visiteur, selon attrition, multiplicité et dépendance. Aucun nombre de jours déduit des 12 330 sessions historiques. Prévoir au moins deux cycles hebdomadaires et attendre que la dernière fenêtre de 7 jours soit mûre ; atteindre aussi la taille requise. Pas d’arrêt opportuniste sur p-value ; règle séquentielle seulement si conçue à l’avance. Un résultat non significatif n’établit pas l’absence d’effet ni l’équivalence.


## Limites qui changent la décision

Source historique d’un site, échantillonnage non aléatoire garanti, absence d’identifiant, de date exacte, prix, promotions, marge et ordre des événements. Impossible de calculer revenu monétaire, rétention ou funnel complet. Les profils identiques peuvent introduire une dépendance ; les IC sont approximatifs sous leurs hypothèses. L’économie comportementale propose des explications à tester, pas des mécanismes mesurés. Une validation prospective et un vrai test randomisé sont nécessaires avant d’annoncer une amélioration.
