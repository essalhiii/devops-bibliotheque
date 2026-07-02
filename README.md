# API de gestion de bibliothèque

![CI](https://github.com/OWNER/REPO/actions/workflows/ci.yml/badge.svg)

Mini-projet DevOps : API REST de gestion d'une bibliothèque avec livres, auteurs, emprunts et retours.

## Pourquoi ce sujet ?

Le sujet choisi est le **n°02 - API de gestion de bibliothèque**. Il est plus simple que les projets avec interface graphique, drag-and-drop, paiement simulé ou API externe, car il peut être réalisé avec une API REST documentée automatiquement et des opérations CRUD classiques.

## Stack technique

- Python 3.12
- FastAPI
- SQLAlchemy
- PostgreSQL en Docker Compose
- Pytest pour les tests
- Ruff pour le linting
- GitHub Actions pour CI/CD
- GitHub Container Registry pour l'image Docker

## Fonctionnalités

- Création et liste des auteurs
- Création, recherche, consultation, mise à jour et suppression des livres
- Gestion des emprunts
- Gestion des retours
- Blocage d'un emprunt si aucun exemplaire n'est disponible
- Documentation interactive disponible sur `/docs`

## Lancement local sans Docker

```bash
python -m venv .venv
source .venv/bin/activate  # Windows : .venv\Scripts\activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

API : http://localhost:8000  
Documentation Swagger : http://localhost:8000/docs

## Lancement avec Docker Compose

```bash
docker compose up --build
```

Puis ouvrir : http://localhost:8000/docs

## Tests et qualité

```bash
ruff check app tests
pytest -q
```

## Exemples d'utilisation avec curl

Créer un auteur :

```bash
curl -X POST http://localhost:8000/authors \
  -H "Content-Type: application/json" \
  -d '{"name":"Victor Hugo"}'
```

Créer un livre :

```bash
curl -X POST http://localhost:8000/books \
  -H "Content-Type: application/json" \
  -d '{"title":"Les Misérables","category":"Roman","total_copies":2,"author_id":1}'
```

Emprunter un livre :

```bash
curl -X POST http://localhost:8000/loans \
  -H "Content-Type: application/json" \
  -d '{"book_id":1,"borrower_name":"Amina El Fassi"}'
```

Retourner un livre :

```bash
curl -X POST http://localhost:8000/loans/1/return
```

## Workflow Git recommandé

```bash
git init
git checkout -b develop
git add .
git commit -m "chore: initialisation du projet"
git remote add origin https://github.com/OWNER/REPO.git
git push -u origin develop
```

Créer ensuite une branche par fonctionnalité :

```bash
git checkout -b feature/books-api
git add .
git commit -m "feat: add books API"
git push -u origin feature/books-api
```

Puis ouvrir une Pull Request vers `develop`. À la fin, ouvrir une Pull Request de `develop` vers `main`.

## Publication Docker

Le pipeline publie automatiquement l'image sur GHCR quand un push réussit sur `main` :

```text
ghcr.io/OWNER/bibliotheque-api:latest
```

Remplacer `OWNER` par le nom du compte ou de l'organisation GitHub.

## Ajouter le collaborateur souf-hamida

Dans GitHub :

1. Ouvrir le dépôt.
2. Aller dans **Settings**.
3. Aller dans **Collaborators** ou **Access**.
4. Cliquer sur **Add people**.
5. Chercher `souf-hamida`.
6. Envoyer l'invitation avec un accès en lecture ou écriture selon la demande de l'enseignant.

## Structure du projet

```text
.
├── app/
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   └── schemas.py
├── tests/
│   └── test_api.py
├── .github/workflows/ci.yml
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

## Livrables à déposer

- Lien du dépôt GitHub
- Rapport PDF
- Lien de l'image Docker publiée
- Lien d'une exécution GitHub Actions réussie
