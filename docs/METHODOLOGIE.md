# Méthodes et décisions

## Unité, collecte et qualité

Une ligne représente une session. UCI indique une session par utilisateur différent sur une période d’un an ; aucun identifiant ni date exacte ne permet de contrôler cette construction. Les mois ne constituent pas une série temporelle horodatée et l’année n’est pas identifiée dans le CSV. Fichier historique déposé en 2018 : aucune représentativité du commerce actuel n’est présumée.

Audit effectif : schéma 18 colonnes, 12 330 lignes, 1 908 achats ; types, valeurs manquantes, doublons et min/max sont exportés. Les valeurs numériques non négatives et taux entre 0 et 1 sont contrôlés. Les types UCI parfois désignés « integer » ne justifient pas d’arrondir les durées. Pas d’imputation, de suppression d’extrêmes ou de doublons automatique. Le CSV original n’est pas réécrit.

## KPI et inférence exploratoire

Conversion = somme du booléen Revenue / nombre de sessions. Sessions avec achat n’est pas nombre de commandes ou d’articles. IC Wilson à 95 % plutôt qu’approximation normale, qui échoue aux extrêmes. Différence New_Visitor moins Returning_Visitor avec IC Newcombe à 95 %, sans ajustement pour facteurs de confusion. Les IC point par point des segments ne sont pas simultanés ; comparer directement des IC qui se chevauchent n’est pas un test.

Trois tests chi-deux de Pearson sans correction de Yates : VisitorType × Revenue, Weekend × Revenue, Month × Revenue. H0 : indépendance. Effectifs attendus minimum et nombre de cellules <5 exportés. Si la condition était violée, ne pas interpréter l’approximation : prévoir regroupement motivé ou méthode exacte/simulation avant inférence. Correction Holm sur cette famille de trois tests, alpha 0,05. V de Cramér décrit l’intensité de l’association. P faible ne prouve ni importance pratique ni causalité. Analyse exploratoire, non préenregistrée ; les coefficients GLM et la comparaison de visiteurs restent exploratoires, sans prétention confirmatoire.

Quantiles de ProductRelated_Duration calculés sur tout l’échantillon pour description uniquement. Ne pas les utiliser pour préparer le modèle ni interpréter la durée comme cause de l’achat : l’achat lui-même peut allonger la visite. Pas de clustering arbitraire ni de score psychologique inventé.

## Disponibilité de l’information et séparation

Scénario : comparer des profils à l’entrée d’une session. Variables candidates fixées avant estimation : mois, visiteur, week-end, OS, navigateur, région, type de trafic et SpecialDay. Toutes traitées comme catégories ; codes numériques ne sont pas des quantités ordinales. `SpecialDay` est discrétisé par ses valeurs observées, sans seuil appris. `PageValues` est lié à la valorisation des pages avant transaction et sa disponibilité temporelle n’est pas garantie : exclu. Toutes les mesures finales de navigation sont exclues également. L’absence de journaux temporels empêche de certifier une utilisation en production. Le modèle est un exercice hors ligne.

Groupes = hash des 17 caractéristiques brutes hors Revenue ; deux enregistrements identiques en caractéristiques ne passent jamais d’un côté à l’autre, même si leurs labels différaient. Première partition d’un StratifiedGroupKFold à 5 plis, shuffle et seed 42 : environ 80 % entraînement / 20 % test, proportions réelles exportées. Les autres plis ne sont pas utilisés pour sélectionner le meilleur résultat. Ces groupes sont des profils identiques, pas des identifiants client. Aucun test temporel fiable sans dates. Évaluation future sur une collecte indépendante nécessaire.

OneHotEncoder apprend uniquement sur entraînement et ignore les catégories inconnues au test ; modalité de référence première catégorie lexicographique avec `drop=first`. Une catégorie inconnue est alors codée comme la référence, limite à surveiller. Régression logistique L2, C=1, aucune pondération de classe, max_iter=2000, seuil 0,5 fixé, pas de recherche de paramètres. Mesures : average precision (AP, souvent appelée PR-AUC, distincte de l’aire trapézoïdale), ROC-AUC, Brier, précision, rappel, accuracy et matrice [TN FP ; FN TP]. Baseline : probabilité constante égale à la prévalence d’entraînement ; décision toujours négative à ce seuil.

IC AP par bootstrap percentile du test, 500 tirages avec seed 42, modèle figé : incertitude d’échantillonnage approximative conditionnelle à ce modèle, pas incertitude du réentraînement. Les répétitions de profils peuvent réduire l’indépendance ; pas d’interprétation populationnelle forte. Le test n’a servi ni au choix des variables ni au seuil. Une itération motivée par les scores demanderait une validation interne et un nouveau test externe.

## Interpréter une logistique

Coefficients sklearn régularisés et OR dans `model_coefficients.csv` : variation des odds par modalité contre référence, toutes autres variables incluses égales ; pas de p-values classiques pour ce modèle pénalisé.

Un second GLM binomial réduit, non pénalisé, utilise uniquement entraînement : Weekend + VisitorType + Month. Références explicites : semaine, Returning_Visitor, May. Intercept = odds de référence, pas un effet. IC Wald exponentiés et erreurs robustes HC3 ; surveiller modalités rares, colinéarité et séparation. Aucun coefficient de comportement final n’est utilisé. Ajustement limité, biais de variables omises possible ; OR ≠ ratio de probabilités et OR ≠ effet causal. Significativité exploratoire, pas de classement automatique des « leviers ». Pas d’affirmation de calibration en production ; Brier seul ne suffit pas à l’établir.

## Limites métier

Pas de prix, panier, marge, device fiable (OS seul ne suffit pas), pages individuelles, contenu, ordre des événements, identifiant ni exposition à des campagnes/expériences. Pas d’analyse de rétention, funnel complet ou A/B rétrospectif. Les mécanismes comportementaux ne sont pas mesurés. Les différences de mois confondent saison, offres, visiteurs et trafic. Les sessions ne prouvent ni fidélité ni attention limitée. La mise en production nécessiterait consentement, instrumentation, validation de disponibilité et suivi de dérive.
