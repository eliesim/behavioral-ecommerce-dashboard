# Behavioral E-commerce Analytics — dashboard

Application Streamlit/Plotly en français et en anglais, accompagnant le portfolio https://eliesimonin.eu/portfolio/.

Ce dossier est le paquet de déploiement du dashboard : données officielles UCI 468, filtres et KPI calculés à la volée, résultats statistiques préalablement calculés. Le dépôt complet d’analyse fourni séparément contient les notebooks exécutés, scripts de modélisation, SQL et tests. Les scripts ne réentraînent aucun modèle pendant la navigation.

## Déploiement sur Streamlit Community Cloud

1. Créer un dépôt GitHub, par exemple `behavioral-ecommerce-dashboard`.
2. Placer le CONTENU de ce dossier à la racine du dépôt : `app.py`, `requirements.txt`, les dossiers `src`, `data`, `reports`, `.streamlit` et les fichiers d’attribution. Ne pas déposer le fichier ZIP tel quel.
3. Dans https://share.streamlit.io/ choisir Create app, puis le dépôt et la branche `main`.
4. Main file path : `app.py`. Advanced settings : Python 3.12. Aucun secret requis.
5. Déployer, attendre la fin du démarrage et vérifier les filtres, la langue et les résultats. Copier l’URL réellement obtenue pour ajouter un lien au portfolio.

Documentation officielle : https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

## Exécution locale

```sh
python -m venv .venv
# Windows
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python -m streamlit run app.py
```

Sous macOS/Linux, remplacer `.venv/Scripts/python` par `.venv/bin/python`. Python 3.12 recommandé pour les versions fixes livrées. Le CSV est livré et son hash vérifié : pas de téléchargement UCI requis au démarrage. Ne pas modifier le fichier brut.

## Interprétation

Revenue indique une session ayant abouti à un achat, aucun montant. Les résultats sont observationnels, sans preuve causale. Les filtres recalculent les KPI descriptifs ; l’onglet statistiques présente les résultats fixes de l’étude complète, indépendants des filtres. Les limites du modèle et propositions d’expériences sont explicites.

## Attribution

Sakar, C. & Kastro, Y. (2018). Online Shoppers Purchasing Intention Dataset. UCI Machine Learning Repository. https://doi.org/10.24432/C5F88Q — CC BY 4.0. Voir DATA_LICENSE.md. Code sous licence MIT. Développement assisté par IA.
