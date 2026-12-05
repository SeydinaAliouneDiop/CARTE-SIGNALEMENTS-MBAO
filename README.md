# Carte des signalements - ZAC Mbao

Application web cartographique de signalement géolocalisé sur la zone de la ZAC de Mbao (Dakar, Sénégal). Chaque signalement est positionné sur la carte avec un type, une description, une date et une photo facultative.

Démo : https://carte-signalements-mbao-1.onrender.com

## Stack technique

| Couche | Technologie |
|---|---|
| Backend | Python, Flask, Flask-CORS |
| ORM et données spatiales | Flask-SQLAlchemy, SQLAlchemy, GeoAlchemy2 |
| Base de données | PostgreSQL / PostGIS (Neon) |
| Serveur d'application | Gunicorn |
| Hébergement | Render |
| API | REST (JSON) |

## Apports concrets du projet

- **Remontée de terrain simplifiée** : les habitants ou les acteurs locaux signalent un problème (déchets, voirie, éclairage, inondation, etc.) directement depuis une carte, avec sa position exacte.
- **Données spatiales exploitables** : les signalements sont stockés en géométries PostGIS et peuvent être exportés vers QGIS ou tout autre outil SIG pour des analyses (concentrations, zones à risque, évolution dans le temps).
- **Aide à la décision** : une vue d'ensemble des problèmes récurrents permet aux gestionnaires de la zone de prioriser les interventions.
- **Base réutilisable** : l'API REST peut alimenter d'autres applications (tableau de bord, application mobile) et l'architecture s'adapte à d'autres quartiers ou d'autres thématiques.

## Auteur

Seydina Alioune Diop, étudiant en BTS Géomatique, Dakar
GitHub : https://github.com/SeydinaAliouneDiop
