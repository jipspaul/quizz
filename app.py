import os
import json
import sqlite3
from typing import List, Optional, Tuple
from datetime import datetime

import requests
from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret")

# Base SQLite pour le classement
DB_PATH = os.path.join(os.path.dirname(__file__), "scores.db")

# Thèmes disponibles (sans questions prédéfinies)

THEMES = ["Maths", "Géographie"]

DEFAULT_QUESTIONS = [
    {"question": "Question 1 (exemple)", "options": ["A", "B", "C", "D"], "answer": "A"},
    {"question": "Question 2 (exemple)", "options": ["A", "B", "C", "D"], "answer": "B"},
    {"question": "Question 3 (exemple)", "options": ["A", "B", "C", "D"], "answer": "C"},
    {"question": "Question 4 (exemple)", "options": ["A", "B", "C", "D"], "answer": "D"},
    {"question": "Question 5 (exemple)", "options": ["A", "B", "C", "D"], "answer": "A"},
    {"question": "Question 6 (exemple)", "options": ["A", "B", "C", "D"], "answer": "B"},
    {"question": "Question 7 (exemple)", "options": ["A", "B", "C", "D"], "answer": "C"},
    {"question": "Question 8 (exemple)", "options": ["A", "B", "C", "D"], "answer": "D"},
    {"question": "Question 9 (exemple)", "options": ["A", "B", "C", "D"], "answer": "A"},
    {"question": "Question 10 (exemple)", "options": ["A", "B", "C", "D"], "answer": "B"},
]


# -----------------
# OpenAI integration
# -----------------

def extract_output_text(data: dict) -> str:
    if isinstance(data, dict) and isinstance(data.get("output_text"), str) and data["output_text"].strip():
        return data["output_text"].strip()
    out = data.get("output", []) if isinstance(data, dict) else []
    texts: List[str] = []
    if isinstance(out, list):
        for item in out:
            content = item.get("content", []) if isinstance(item, dict) else []
            if isinstance(content, list):
                for block in content:
                    if block.get("type") == "output_text" and isinstance(block.get("text"), str):
                        texts.append(block["text"])
    if texts:
        return "\n".join(t.strip() for t in texts if t.strip())
    return ""


def generate_questions_via_api(theme: str, level: Optional[str] = None) -> Tuple[Optional[List[dict]], Optional[str]]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None, "OPENAI_API_KEY n'est pas défini"

    url = "https://api.openai.com/v1/responses"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }

    system_prompt = (
        'Tu génères 10 questions QCM courtes en français sur un thème donné. '
        'Réponds UNIQUEMENT avec un objet JSON valide, sans texte avant ou après. '
        'Format strict: {"questions": [ {"question": "texte", "options": ["A","B","C","D"], "answer": "A" } ] }. '
        'Les guillemets doivent être correctement échappés. '
        'Pas de commentaires, pas de markdown, juste le JSON brut.'
    )
    lvl = (level or "Moyen").strip()
    
    if lvl == "Facile":
        difficulty_instruction = (
            "Niveau FACILE: Génère 10 questions avec une difficulté variable à l'intérieur du niveau Facile. "
            "Les 3-4 premières doivent être très basiques (définitions évidentes, faits très connus). "
            "Les questions du milieu (5-7) doivent être faciles mais nécessitent un peu de connaissance. "
            "Les 3-4 dernières doivent être faciles mais un peu moins évidentes que les premières. "
            "Les mauvaises options doivent rester clairement différentes de la bonne réponse dans tout le niveau."
        )
    elif lvl == "Difficile":
        difficulty_instruction = (
            "Niveau DIFFICILE: Génère 10 questions avec une difficulté variable à l'intérieur du niveau Difficile. "
            "Les 3-4 premières doivent être complexes mais abordables (require réflexion sérieuse). "
            "Les questions du milieu (5-7) doivent être très difficiles (options très plausibles et proches). "
            "Les 3-4 dernières doivent être extrêmement difficiles (subtilités, pièges, connaissances approfondies). "
            "Les mauvaises options doivent progressivement devenir plus plausibles et difficiles à distinguer."
        )
    else:  # Moyen
        difficulty_instruction = (
            "Niveau MOYEN: Génère 10 questions avec une difficulté progressive à l'intérieur du niveau Moyen. "
            "Les 3-4 premières doivent être faciles à moyennes (faits directs, un peu de réflexion). "
            "Les questions du milieu (5-7) doivent être d'une difficulté moyenne (demandent réflexion). "
            "Les 3-4 dernières doivent être moyennes à plus difficiles (options plausibles, nécessite bonne compréhension). "
            "Varie progressivement la plausibilité des mauvaises options."
        )
    
    user_prompt = (
        f"Thème: {theme}. Niveau: {lvl}.\n{difficulty_instruction}\n"
        "Donne 10 questions, 4 options chacune, une seule bonne réponse. "
        "La bonne réponse doit être l'une des options. "
        "Varie bien la difficulté dans tout le niveau pour un progression progressive."
    )

    payload = {
        "model": "gpt-4.1-mini",
        "input": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }

    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
    except requests.RequestException as exc:
        return None, f"Erreur réseau: {exc}"

    if resp.status_code >= 400:
        try:
            err = resp.json()
            return None, f"HTTP {resp.status_code}: {json.dumps(err, ensure_ascii=False)}"
        except Exception:
            return None, f"HTTP {resp.status_code}: {resp.text}"

    try:
        data = resp.json()
    except ValueError:
        return None, "Réponse non JSON reçue"

    output_text = extract_output_text(data)
    if not output_text:
        return None, "Impossible d'extraire le texte de sortie"

    # Nettoyer le texte pour extraire uniquement le JSON
    output_text = output_text.strip()
    
    # Chercher le JSON entre les marqueurs de code si présents
    if "```json" in output_text:
        start = output_text.find("```json") + 7
        end = output_text.find("```", start)
        if end != -1:
            output_text = output_text[start:end].strip()
    elif "```" in output_text:
        start = output_text.find("```") + 3
        end = output_text.find("```", start)
        if end != -1:
            output_text = output_text[start:end].strip()
    
    # Trouver le premier { et le dernier }
    first_brace = output_text.find("{")
    last_brace = output_text.rfind("}")
    if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
        output_text = output_text[first_brace:last_brace+1]

    try:
        parsed = json.loads(output_text)
    except ValueError as e:
        return None, f"JSON généré invalide: {str(e)[:100]}"

    questions = parsed.get("questions") if isinstance(parsed, dict) else None
    if not questions or not isinstance(questions, list):
        return None, "Structure inattendue: pas de liste 'questions'"

    cleaned: List[dict] = []
    for q in questions:
        if not isinstance(q, dict):
            continue
        question_text = q.get("question")
        options = q.get("options")
        answer = q.get("answer")
        if (
            isinstance(question_text, str)
            and isinstance(options, list)
            and len(options) >= 2
            and isinstance(answer, str)
            and answer in options
        ):
            cleaned.append({
                "question": question_text.strip(),
                "options": [str(opt).strip() for opt in options][:4],
                "answer": answer.strip(),
            })
    if not cleaned:
        return None, "Aucune question valide reçue"
    return cleaned[:10], None


# ---------
# Web pages
# ---------

@app.get("/")
def index():
    persisted = load_persisted_theme_names()
    themes = list(dict.fromkeys(THEMES + persisted))
    api_error = session.pop("api_error", None)
    username = session.get("username", "")
    best_scores = get_best_scores_by_theme()
    levels = ["Facile", "Moyen", "Difficile"]
    selected_level = session.get("level", "Moyen")
    return render_template(
        "index.html",
        themes=themes,
        api_error=api_error,
        username=username,
        best_scores=best_scores,
        levels=levels,
        selected_level=selected_level,
    )


@app.post("/start")
def start():
    theme = (request.form.get("theme") or "").strip()
    username = (request.form.get("username") or "").strip()
    level = (request.form.get("level") or session.get("level") or "Moyen").strip()
    if not username:
        flash("Merci de renseigner un nom d'utilisateur.", "error")
        return redirect(url_for("index"))
    if not theme:
        flash("Merci de saisir ou choisir un thème.", "error")
        return redirect(url_for("index"))

    # Toujours générer de nouvelles questions via l'API
    questions, err = generate_questions_via_api(theme, level)

    if questions is None:
        # Fallback uniquement si l'API échoue
        questions = list(DEFAULT_QUESTIONS)
        session["api_error"] = err
    else:
        session["api_error"] = None
        # Sauvegarder le nouveau thème avec ses questions
        save_theme(theme, questions)

    session["username"] = username
    session["theme"] = theme
    session["level"] = level
    session["questions"] = questions
    session["index"] = 0
    session["score"] = 0
    session["last_feedback"] = None
    return redirect(url_for("quiz"))


@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    theme = session.get("theme")
    username = session.get("username")
    questions: List[dict] = session.get("questions", [])
    index = session.get("index", 0)
    score = session.get("score", 0)
    api_error = session.get("api_error")

    if not questions:
        flash("Aucune question en cours. Choisis un thème.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        choice = request.form.get("choice")
        if not choice:
            flash("Merci de sélectionner une réponse.", "error")
            return redirect(url_for("quiz"))

        current = questions[index]
        if choice == current.get("answer"):
            # bonne réponse -> +1 point
            session["score"] = session.get("score", 0) + 1
            flash("Bravo ! Bonne réponse.", "success")
        else:
            flash("Mauvaise réponse.", "error")

        # passer à la question suivante même si c'est faux
        if index < len(questions) - 1:
            session["index"] = index + 1
            session["last_feedback"] = None
            return redirect(url_for("quiz"))
        return redirect(url_for("finish"))

    current = questions[index]
    progress_text = f"{theme} • Question {index + 1} / {len(questions)}"

    return render_template(
        "quiz.html",
        theme=theme,
        username=username,
        progress=progress_text,
        question=current,
        index=index,
        score=score,
        api_error=api_error,
    )


@app.post("/next")
def next_question():
    questions: List[dict] = session.get("questions", [])
    index = session.get("index", 0)

    if index < len(questions) - 1:
        session["index"] = index + 1
        session["last_feedback"] = None
        return redirect(url_for("quiz"))
    return redirect(url_for("finish"))


@app.get("/finish")
def finish():
    theme = session.get("theme")
    username = session.get("username")
    score = session.get("score", 0)
    # Enregistre le score
    save_score(username=username or "", theme=theme or "", score=score)
    return render_template("finish.html", theme=theme, username=username, score=score)


@app.post("/reset")
def reset():
    # Sauvegarder le thème, le nom d'utilisateur et le niveau avant de réinitialiser
    theme = session.get("theme")
    username = session.get("username")
    level = session.get("level", "Moyen")
    
    # Réinitialiser la session
    session.clear()
    
    # Si on a un thème, recommencer directement le quiz avec ce thème
    if theme and username:
        session["theme"] = theme
        session["username"] = username
        session["level"] = level
        session["score"] = 0
        session["current"] = 0
        
        # Regénérer les questions pour ce thème
        questions = generate_questions(theme, level)
        session["questions"] = questions
        
        return redirect(url_for("quiz"))
    
    # Sinon, retourner à l'index
    return redirect(url_for("index"))


# ---------------
# Scores helpers (SQLite)
# ---------------

def init_db():
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                theme TEXT NOT NULL,
                score INTEGER NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS themes (
                name TEXT PRIMARY KEY,
                questions TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )
        conn.commit()
    finally:
        conn.close()


def save_theme(name: str, questions: List[dict]) -> None:
    init_db()
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            """
            INSERT INTO themes (name, questions, created_at)
            VALUES (?, ?, ?)
            ON CONFLICT(name) DO UPDATE SET questions = excluded.questions, created_at = excluded.created_at
            """,
            (name, json.dumps(questions, ensure_ascii=False), datetime.utcnow().isoformat() + "Z"),
        )
        conn.commit()
    except Exception:
        # Ne bloque pas l'appli si l'écriture échoue
        pass
    finally:
        conn.close()


def load_theme_questions(name: str) -> Optional[List[dict]]:
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        cur = conn.execute("SELECT questions FROM themes WHERE name = ?", (name,))
        row = cur.fetchone()
        if not row:
            return None
        data = json.loads(row["questions"])
        if isinstance(data, list):
            return data
        return None
    except Exception:
        return None
    finally:
        conn.close()


def load_persisted_theme_names() -> List[str]:
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        cur = conn.execute("SELECT name FROM themes ORDER BY created_at DESC")
        rows = cur.fetchall()
        return [r["name"] for r in rows if isinstance(r["name"], str)]
    except Exception:
        return []
    finally:
        conn.close()


def save_score(username: str, theme: str, score: int) -> None:
    init_db()
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            "INSERT INTO scores (username, theme, score, created_at) VALUES (?, ?, ?, ?)",
            (username, theme, int(score), datetime.utcnow().isoformat() + "Z"),
        )
        conn.commit()
    except Exception:
        # Ne bloque pas l'appli si l'écriture échoue
        pass
    finally:
        conn.close()


def load_scores(limit: int = 50) -> List[dict]:
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        cur = conn.execute(
            "SELECT username, theme, score, created_at FROM scores ORDER BY score DESC, created_at DESC LIMIT ?",
            (limit,),
        )
        rows = cur.fetchall()
        return [dict(r) for r in rows]
    except Exception:
        return []
    finally:
        conn.close()


def get_best_scores_by_theme() -> dict:
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        cur = conn.execute(
            "SELECT theme, username, score, created_at FROM scores ORDER BY theme, score DESC, created_at DESC"
        )
        best = {}
        for row in cur.fetchall():
            theme = row["theme"]
            if theme in best:
                continue
            best[theme] = {
                "username": row["username"],
                "score": row["score"],
                "created_at": row["created_at"],
            }
        return best
    except Exception:
        return {}
    finally:
        conn.close()


@app.get("/scores")
def scores():
    data = load_scores()
    return render_template("scores.html", scores=data)


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=True)
