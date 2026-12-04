# Quiz Football — Backend

API Flask du projet Quiz Football (ESIEE Paris — Kadir ERSOY et Mohamed FARAH).

## 1. Prérequis

- Docker Desktop installé et démarré.
- Postman (application Desktop ou extension Postman pour VS Code).
- Importer dans Postman les trois fichiers présents dans le dossier `postman/` :
  - La collection `Quiz TDD` : tests de l'API fournis par le professeur.
  - La collection `Data generation` : génération des 20 questions sur le football.
  - L'environnement `Quiz.postman_environment.json` : variables Postman préconfigurées.
- Sélectionner l'environnement `Quiz - Local` dans Postman. Aucune variable Postman n'est à renseigner manuellement.

## 2. Lancer l'API avec Docker

Ouvrir un terminal Git Bash dans le dossier `quiz-app/quiz-api`.

**Configurer le fichier `.env`** (uniquement s'il n'existe pas) :

```bash
cp .env.example .env
```

Conserver le hash `ADMIN_PASSWORD_MD5` sans guillemets. Le fichier `.env.example` reste inchangé.

**Construire l'image Docker :**

```bash
docker image build -t quiz-local-api .
```

**Démarrer le conteneur :**

```bash
docker container run -it --rm --env-file .env -p 5000:5000 --name quiz-local-api quiz-local-api
```

- Adresse de l'API : http://localhost:5000
- Vérification : http://localhost:5000/quiz-info
- Arrêt du conteneur : `Ctrl+C`.

## 3. Tester l'API et générer le quiz

Une fois le conteneur démarré, sélectionner l'environnement `Quiz - Local` dans Postman :

1. Exécuter la collection `Quiz TDD` pour tester l'API (facultatif pour simplement jouer au quiz).
2. Exécuter la collection `Data generation` pour générer les 20 questions.

Utiliser le Collection Runner (une seule itération) ou exécuter les requêtes dans leur ordre d'apparition. Le token JWT est récupéré automatiquement lors du login.

Après la génération, `GET /quiz-info` doit retourner :

```json
{"size": 20, "scores": []}
```

## 4. Diagramme de la base de données

Le schéma relationnel de la base SQLite est disponible dans le dossier [`docs/`](docs/diagramme-BDD.pdf). Il présente les tables `questions`, `answers` et `participations`, leurs champs et leurs relations.

## 5. Lancer sans Docker (Windows, facultatif)

Avec Python 3.13 installé et le fichier `.env` configuré, depuis Git Bash :

```bash
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe app.py
```

## À savoir

- Le fichier `quiz.db` n'est pas nécessaire au préalable : la base et ses tables sont créées automatiquement.
- Les données du conteneur sont perdues à son arrêt (`--rm`). Relancer `Data generation` pour retrouver les questions, également après les tests du professeur.
- Reconstruire l'image Docker après une modification du code.
- Ne pas lancer Flask localement et Docker simultanément sur le port 5000.
- Ne pas versionner `.env` ni `quiz.db`. Conserver `.env.example` dans Git.
- L'environnement Postman contient le mot de passe de démonstration du TP. Il est réservé au projet et le dépôt doit rester privé.
