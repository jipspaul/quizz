# Quiz Flask (génération de questions par ChatGPT)

Application web Flask pour choisir un thème, générer 10 questions QCM via l'API OpenAI (Responses API), répondre aux questions une par une, et afficher la progression.

## Prérequis
- Python 3.10+
- Dépendances Python (Flask, requests)
- Clé API OpenAI exportée dans `OPENAI_API_KEY`

## Installation

```bash
cd /home/jips/python
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuration

```bash
export OPENAI_API_KEY="votre_cle_api"
# (Optionnel) clé Flask pour sessions
export FLASK_SECRET_KEY="une_cle_secrete_de_dev"
```

## Lancer l'appli

```bash
python app.py
```

Puis ouvrez http://localhost:5000

## Notes
- Classement stocké en SQLite dans `scores.db` (créé automatiquement). Le tableau des scores est accessible sur `/scores`.
- En cas d'erreur API (clé manquante, réseau, HTTP, JSON invalide), un message s'affiche et l'appli bascule sur des questions locales par défaut.
- Les thèmes intégrés sont listés en page d'accueil; vous pouvez saisir n'importe quel autre thème librement.
- Modifiez `THEMES` et `DEFAULT_QUESTIONS` dans `app.py` pour personnaliser les questions locales.
