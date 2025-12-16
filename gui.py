import json
import os

import requests
from guizero import App, Text, PushButton, Box, TextBox

class Quiz:
    def __init__(self, app):
        self.app = app

        # Dictionnaire de thèmes (10 questions par thème)
        self.themes = {
            "Maths": [
                {
                    "question": "Combien font 5 × 8 ?",
                    "options": ["30", "35", "40", "45"],
                    "answer": "40",
                },
                {
                    "question": "Quelle est la valeur de x dans l’équation x + 7 = 15 ?",
                    "options": ["6", "7", "8", "9"],
                    "answer": "8",
                },
                {
                    "question": "Quelle est la fraction simplifiée de 12/18 ?",
                    "options": ["2/3", "3/2", "6/9", "4/9"],
                    "answer": "2/3",
                },
                {
                    "question": "Combien font 3² + 4² ?",
                    "options": ["12", "25", "49", "7"],
                    "answer": "25",
                },
                {
                    "question": "Quel est le périmètre d’un carré de côté 6 cm ?",
                    "options": ["12 cm", "18 cm", "24 cm", "36 cm"],
                    "answer": "24 cm",
                },
                {
                    "question": "Si 3 cahiers coûtent 6 €, combien coûtent 5 cahiers ?",
                    "options": ["8 €", "9 €", "10 €", "12 €"],
                    "answer": "10 €",
                },
                {
                    "question": "Quelle est la valeur de √49 ?",
                    "options": ["6", "7", "8", "9"],
                    "answer": "7",
                },
                {
                    "question": "Dans un triangle rectangle, comment s’appelle le plus grand côté ?",
                    "options": ["La médiane", "L’hypoténuse", "La hauteur", "La diagonale"],
                    "answer": "L’hypoténuse",
                },
                {
                    "question": "Quelle est la moyenne des nombres 4, 6 et 10 ?",
                    "options": ["6", "7", "8", "10"],
                    "answer": "7",
                },
                {
                    "question": "Quel est le résultat de 2³ ?",
                    "options": ["6", "8", "9", "12"],
                    "answer": "8",
                },
            ],
            "Géographie": [
                {
                    "question": "Quelle est la capitale de la France ?",
                    "options": ["Paris", "Lyon", "Marseille", "Nice"],
                    "answer": "Paris",
                },
                {
                    "question": "Quel est le plus long fleuve du monde ?",
                    "options": ["Nil", "Amazone", "Yangzi Jiang", "Mississippi"],
                    "answer": "Amazone",
                },
                {
                    "question": "Quel pays a la plus grande population ?",
                    "options": ["Inde", "Chine", "États-Unis", "Indonésie"],
                    "answer": "Inde",
                },
                {
                    "question": "Quel océan borde l’ouest de l’Europe ?",
                    "options": ["Atlantique", "Pacifique", "Indien", "Arctique"],
                    "answer": "Atlantique",
                },
                {
                    "question": "Quel est le désert le plus vaste ?",
                    "options": ["Sahara", "Gobi", "Kalahari", "Arctique"],
                    "answer": "Sahara",
                },
                {
                    "question": "Sur quel continent se trouve l’Argentine ?",
                    "options": ["Amérique du Sud", "Europe", "Asie", "Océanie"],
                    "answer": "Amérique du Sud",
                },
                {
                    "question": "Quel pays a pour capitale Canberra ?",
                    "options": ["Australie", "Nouvelle-Zélande", "Canada", "Afrique du Sud"],
                    "answer": "Australie",
                },
                {
                    "question": "Quel pays est connu comme le Pays du Soleil-Levant ?",
                    "options": ["Japon", "Chine", "Corée du Sud", "Thaïlande"],
                    "answer": "Japon",
                },
                {
                    "question": "Quel est le plus grand océan ?",
                    "options": ["Pacifique", "Atlantique", "Indien", "Arctique"],
                    "answer": "Pacifique",
                },
                {
                    "question": "Combien y a-t-il de continents ?",
                    "options": ["5", "6", "7", "8"],
                    "answer": "7",
                },
            ],
        }

        # Questions par défaut utilisées pour tout nouveau thème saisi
        self.default_questions = [
            {
                "question": "Question 1 (exemple)",
                "options": ["A", "B", "C", "D"],
                "answer": "A",
            },
            {
                "question": "Question 2 (exemple)",
                "options": ["A", "B", "C", "D"],
                "answer": "B",
            },
            {
                "question": "Question 3 (exemple)",
                "options": ["A", "B", "C", "D"],
                "answer": "C",
            },
            {
                "question": "Question 4 (exemple)",
                "options": ["A", "B", "C", "D"],
                "answer": "D",
            },
            {
                "question": "Question 5 (exemple)",
                "options": ["A", "B", "C", "D"],
                "answer": "A",
            },
            {
                "question": "Question 6 (exemple)",
                "options": ["A", "B", "C", "D"],
                "answer": "B",
            },
            {
                "question": "Question 7 (exemple)",
                "options": ["A", "B", "C", "D"],
                "answer": "C",
            },
            {
                "question": "Question 8 (exemple)",
                "options": ["A", "B", "C", "D"],
                "answer": "D",
            },
            {
                "question": "Question 9 (exemple)",
                "options": ["A", "B", "C", "D"],
                "answer": "A",
            },
            {
                "question": "Question 10 (exemple)",
                "options": ["A", "B", "C", "D"],
                "answer": "B",
            },
        ]

        self.selected_theme = None
        self.selected_questions = []
        self.current_index = 0

        # Page de choix de thème
        self.theme_page = Box(app, layout="column", align="center")
        Text(
            self.theme_page,
            text="Choisis un thème pour démarrer",
            size=18,
            color="black",
        )
        Text(
            self.theme_page,
            text="(10 questions par thème)",
            size=12,
            color="gray",
        )
        # Sélection par boutons
        self.theme_buttons = Box(self.theme_page, layout="grid")
        self.theme_button_count = 0
        for index, theme in enumerate(self.themes.keys()):
            self.add_theme_button(theme)

        # Sélection libre en saisissant le nom du thème
        Text(self.theme_page, text="…ou tape le nom exact du thème", size=10, color="gray")
        self.theme_box = Box(self.theme_page, layout="grid")
        self.theme_textbox = TextBox(self.theme_box, width=20, grid=[0, 0])
        PushButton(
            self.theme_box,
            text="Valider le thème saisi",
            width=18,
            command=self.choose_theme_from_input,
            grid=[1, 0],
        )
        self.theme_error = Text(
            self.theme_page,
            text="",
            size=10,
            color="red",
        )

        # Page du quiz
        self.quiz_page = Box(app, layout="column", align="center")
        self.quiz_page.hide()

        self.title = Text(
            self.quiz_page,
            text="Quiz interactif",
            size=24,
            color="black"
        )

        self.subtitle = Text(
            self.quiz_page,
            text="Réponds aux 10 questions du thème choisi",
            size=14,
            color="gray"
        )

        self.progress = Text(
            self.quiz_page,
            text="",
            size=12,
            color="gray"
        )

        self.question = Text(
            self.quiz_page,
            text="",
            size=16,
            color="black"
        )

        self.result = Text(
            self.quiz_page,
            text="",
            size=16,
            color="black"
        )

        # Affiche les erreurs API (ex: absence de clé ou HTTP)
        self.api_error = Text(
            self.quiz_page,
            text="",
            size=10,
            color="red",
        )

        self.buttons_box = Box(self.quiz_page, layout="grid")

        self.next_button = PushButton(
            self.quiz_page,
            text="Question suivante",
            width=18,
            command=self.next_question
        )
        self.next_button.disable()

        self.back_button = PushButton(
            self.quiz_page,
            text="Retour au choix du thème",
            width=18,
            command=self.back_to_theme_menu,
        )
        self.back_button.disable()

    def start_quiz(self, theme):
        self.selected_theme = theme
        self.api_error.value = ""

        generated = self.generate_questions_via_api(theme)

        if generated:
            self.selected_questions = generated[:10]
        else:
            # Fallback: thèmes locaux ou questions par défaut
            base_questions = self.themes.get(theme) or [dict(q) for q in self.default_questions]
            self.selected_questions = base_questions[:10]
        self.current_index = 0
        self.theme_page.hide()
        self.quiz_page.show()
        self.show_question(self.current_index)

    def choose_theme_from_input(self):
        name = self.theme_textbox.value.strip()
        if not name:
            self.theme_error.value = "Merci de saisir un thème"
            return
        if name not in self.themes:
            # Crée un nouveau thème avec les questions par défaut (copie défensive)
            self.themes[name] = [dict(q) for q in self.default_questions]
            self.add_theme_button(name)
            self.theme_error.value = "Nouveau thème créé avec des questions par défaut"
        else:
            self.theme_error.value = ""
        self.start_quiz(name)

    def generate_questions_via_api(self, theme):
        """Utilise l'API OpenAI pour générer 10 questions QCM sur le thème demandé."""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            self.api_error.value = "OPENAI_API_KEY n'est pas défini"
            return None

        url = "https://api.openai.com/v1/responses"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        }

        system_prompt = (
            "Tu génères 10 questions QCM courtes en français sur un thème donné. "
            "Réponds uniquement en JSON, format: {\"questions\": [ {\"question\": str, \"options\": [str,str,str,str], \"answer\": str } ] }. "
            "Pas de texte hors JSON."
        )

        user_prompt = (
            f"Thème: {theme}. Donne 10 questions, 4 options, une seule bonne réponse. "
            "La bonne réponse doit être l'une des options."
        )

        payload = {
            "model": "gpt-4.1-mini",
            "input": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }

        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=20)
        except requests.RequestException as exc:
            self.api_error.value = f"Erreur réseau: {exc}"
            return None

        if resp.status_code >= 400:
            try:
                err = resp.json()
                self.api_error.value = f"HTTP {resp.status_code}: {json.dumps(err)}"
            except Exception:
                self.api_error.value = f"HTTP {resp.status_code}: {resp.text}"
            return None

        try:
            data = resp.json()
        except ValueError:
            self.api_error.value = "Réponse non JSON reçue"
            return None

        output_text = self._extract_output_text(data)
        if not output_text:
            self.api_error.value = "Impossible d'extraire le texte de sortie"
            return None

        try:
            parsed = json.loads(output_text)
        except ValueError:
            self.api_error.value = "JSON généré invalide"
            return None

        questions = parsed.get("questions") if isinstance(parsed, dict) else None
        if not questions or not isinstance(questions, list):
            self.api_error.value = "Structure inattendue: pas de liste 'questions'"
            return None

        # Filtre pour ne garder que les entrées valides
        cleaned = []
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
            self.api_error.value = "Aucune question valide reçue"
            return None

        # Assure 10 questions max
        return cleaned[:10]

    def _extract_output_text(self, data):
        """Compat helper pour l'API Responses: extrait le champ texte principal."""
        if isinstance(data, dict) and isinstance(data.get("output_text"), str) and data["output_text"].strip():
            return data["output_text"].strip()

        out = data.get("output", []) if isinstance(data, dict) else []
        texts = []
        if isinstance(out, list):
            for item in out:
                content = item.get("content", []) if isinstance(item, dict) else []
                if isinstance(content, list):
                    for block in content:
                        if block.get("type") == "output_text" and isinstance(block.get("text"), str):
                            texts.append(block["text"])

        if texts:
            return "\n".join(t.strip() for t in texts if isinstance(t, str) and t.strip())
        return ""

    def check_answer(self, answer):
        current = self.selected_questions[self.current_index]
        if answer == current["answer"]:
            self.result.value = "Bravo ! Bonne réponse"
            self.result.color = "green"
            self.next_button.enable()
        else:
            self.result.value = "Perdu, essaie encore"
            self.result.color = "red"

    def create_buttons(self, answers):
        # Nettoie les boutons existants avant de recréer ceux de la nouvelle question
        for child in list(self.buttons_box.children):
            child.destroy()

        for index, text in enumerate(answers):
            PushButton(
                self.buttons_box,
                text=text,
                width=12,
                command=lambda t=text: self.check_answer(t),
                grid=[index % 2, index // 2]
            )

    def show_question(self, index):
        total = len(self.selected_questions)
        self.progress.value = f"{self.selected_theme} • Question {index + 1} / {total}"

        current = self.selected_questions[index]
        self.question.value = current["question"]
        self.result.value = ""
        self.next_button.disable()
        self.back_button.disable()

        self.create_buttons(current["options"])

    def next_question(self):
        if self.current_index < len(self.selected_questions) - 1:
            self.current_index += 1
            self.show_question(self.current_index)
        else:
            self.result.value = "Quiz terminé !"
            self.result.color = "blue"
            self.next_button.disable()
            # Désactive les boutons de réponse une fois le quiz fini
            for child in list(self.buttons_box.children):
                child.disable()
            self.back_button.enable()

    def back_to_theme_menu(self):
        # Réinitialise l’interface pour revenir au choix de thème
        self.quiz_page.hide()
        self.theme_page.show()
        self.selected_theme = None
        self.selected_questions = []
        self.current_index = 0
        self.result.value = ""
        self.progress.value = ""
        self.question.value = ""
        self.theme_textbox.value = ""
        self.theme_error.value = ""

    def add_theme_button(self, theme_name):
        # Ajoute un bouton dans la grille pour le nouveau thème
        row = self.theme_button_count // 2
        col = self.theme_button_count % 2
        PushButton(
            self.theme_buttons,
            text=theme_name,
            width=16,
            command=lambda t=theme_name: self.start_quiz(t),
            grid=[col, row],
        )
        self.theme_button_count += 1


# =======================
# Lancement de l'application
# =======================

app = App(
    title="Quiz moderne",
    width=400,
    height=300,
    bg="white"
)

quiz = Quiz(app)

app.display()
