# Quiz Football — Backend

API Flask du projet Quiz Football (ESIEE Paris — Kadir ERSOY et Mohamed FARAH).

## 1. Lancer l'API avec Docker

Prérequis : Docker Desktop démarré et Postman pour les tests.

Depuis le dossier `quiz-app/quiz-api`, ouvrir un terminal Git Bash.

**Configurer l'environnement** (uniquement si le fichier `.env` n'existe pas) :

```bash
cp .env.example .env
```

Conserver la valeur de `ADMIN_PASSWORD_MD5` sans guillemets dans le fichier `.env`.

**Construire l'image Docker :**

```bash
docker image build -t quiz-local-api .
```

**Démarrer le conteneur :**

```bash
docker container run -it --rm --env-file .env -p 5000:5000 --name quiz-local-api quiz-local-api
```

API accessible sur : http://localhost:5000

Vérification : http://localhost:5000/quiz-info

Pour arrêter le conteneur, utiliser `Ctrl+C`.

## 2. Générer les questions et tester l'API

Importer les deux collections du dossier `postman/` et configurer l'environnement Postman :

| Variable | Valeur |
| --- | --- |
| `baseUrl` | `http://127.0.0.1:5000` |
| `pwd` | Mot de passe administrateur de démonstration (en clair) |
| `access_token` | Vide, renseigné automatiquement au login |

- `Quiz TDD` : exécuter les tests du professeur.
- `Data generation` : générer les 20 questions sur le football après les tests.

Exécuter les collections dans l'ordre des requêtes, avec une seule itération.

Après la génération, `/quiz-info` doit retourner :

```json
{"size": 20, "scores": []}
```

## 3. Lancer sans Docker (Windows)

Avec Python 3.13 et le fichier `.env` configuré, depuis Git Bash :

```bash
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe app.py
```

## À savoir

- La base SQLite est créée automatiquement au démarrage.
- Les données du conteneur sont perdues à son arrêt (`--rm`). Relancer `Data generation` pour retrouver les questions.
- Reconstruire l'image Docker après une modification du code.
- Ne pas lancer Flask localement et Docker simultanément sur le port 5000.
- Les fichiers `.env` et `quiz.db` ne doivent pas être versionnés. Le fichier `.env.example` reste disponible dans Git.
