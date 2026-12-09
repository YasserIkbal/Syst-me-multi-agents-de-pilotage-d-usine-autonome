# Rapport TP6 — Conteneurisation avec Docker

**Projet :** Système Multi-Agents Usine Autonome
**Version :** 1.0.0

## Mesures relevées

### T3 : contexte de build
| Version | Taille contexte sans .dockerignore | Taille contexte avec .dockerignore |
|---------|-------------------------------------|-------------------------------------|
| v1      | À mesurer                           | À mesurer                           |

### T4 : image v1
| Mesure | Valeur |
|--------|--------|
| Taille image | À mesurer |
| Temps build à froid | À mesurer |
| Temps rebuild après modif code | À mesurer |

### T5 : image v2
| Mesure | Valeur |
|--------|--------|
| Taille image | À mesurer |
| Temps build à froid | À mesurer |
| Temps rebuild après modif code | À mesurer |
| Temps rebuild après modif requirements | À mesurer |

## Sortie du test de réception (T12)

```
À compléter après python scripts/smoke_test.py
```

## Réponses aux questions

### Q1 : Pourquoi `COPY requirements.txt` avant `COPY api/` ?
Les dépendances changent rarement. En les copiant en premier, la couche `RUN pip install` reste en cache tant que `requirements.txt` ne change pas. Modifier le code ne déclenche plus une réinstallation complète.

### Q2 : Pourquoi `--host 0.0.0.0` dans le conteneur ?
Dans un conteneur, `127.0.0.1` désigne le conteneur lui-même. L'hôte ne peut pas y accéder. `0.0.0.0` signifie "écouter sur toutes les interfaces", ce qui permet à l'hôte et aux autres conteneurs du réseau d'atteindre le service.

### Q3 : Pourquoi la v3 (multi-stage) n'est pas plus petite que la v2 ?
Le builder Python 3.11-slim contient déjà pip et les outils de build. Les dépendances du projet (FastAPI, scikit-learn, numpy) sont volumineuses et doivent être copiées intégralement dans le runtime. Le gain du multi-stage est surtout visible quand la phase de build nécessite des compilateurs (gcc, make) absents du runtime.

### Q4 : Pourquoi `API_URL: http://api:8000` et pas `localhost` ?
Dans Docker Compose, chaque service a son propre réseau. `localhost` dans le conteneur `ui` désigne `ui` lui-même, pas l'API. Les services se joignent par leur **nom de service** (`api`) sur le réseau Compose `backend`.

### Q5 : Pourquoi ne jamais mettre un secret dans un Dockerfile ?
Une valeur définie par `ENV` ou `ARG` est gravée dans les couches de l'image. Elle est lisible par `docker history` et `docker inspect` même après suppression de la ligne. On fournit les secrets à l'exécution via `env_file`, secrets Compose, ou variables d'environnement de l'orchestrateur.

## Difficultés rencontrées

| Étape | Problème | Solution |
|-------|---------|---------|
| | | |

## Répartition du travail

| Tâche | Responsable |
|-------|------------|
| Dockerfile API | |
| docker-compose.yml | |
| Tests conformité | |
| Rapport | |
