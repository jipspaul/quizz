import requests
import os
import sys
import json

API_KEY = os.getenv("OPENAI_API_KEY")
if not API_KEY:
    print("❌ La variable d’environnement OPENAI_API_KEY n’est pas définie")
    sys.exit(1)

URL = "https://api.openai.com/v1/responses"

HEADERS = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {API_KEY}",
}

MODEL = "gpt-4.1-mini"




def extract_text(data: dict) -> str:
    # 1) Si un helper output_text existe, on l’utilise
    if isinstance(data, dict) and isinstance(data.get("output_text"), str) and data["output_text"].strip():
        return data["output_text"].strip()

    # 2) Sinon, on parcourt la structure "output" (format Responses API)
    out = data.get("output", [])
    texts = []
    if isinstance(out, list):
        for item in out:
            # item.content est souvent une liste de blocs
            content = item.get("content", [])
            if isinstance(content, list):
                for block in content:
                    if block.get("type") == "output_text" and isinstance(block.get("text"), str):
                        texts.append(block["text"])

    if texts:
        return "\n".join(t.strip() for t in texts if t.strip())

    # 3) Fallback: rien trouvé
    return ""

print("🤖 ChatGPT CLI (tape 'exit' pour quitter)\n")

conversation = [
    {"role": "system", "content": "Tu es un assistant clair et concis."}
]

while True:
    try:
        question = input("🧑 Vous > ").strip()
        if question.lower() in ("exit", "quit"):
            print("👋 À bientôt !")
            break
        if not question:
            continue

        conversation.append({"role": "user", "content": question})

        payload = {
            "model": MODEL,
            "input": conversation
        }

        resp = requests.post(URL, headers=HEADERS, json=payload, timeout=60)

        # Si erreur HTTP, on affiche le détail JSON si possible
        if resp.status_code >= 400:
            try:
                err = resp.json()
                print(f"❌ HTTP {resp.status_code} : {json.dumps(err, ensure_ascii=False, indent=2)}\n")
            except Exception:
                print(f"❌ HTTP {resp.status_code} : {resp.text}\n")
            continue

        data = resp.json()
        answer = extract_text(data)

        if not answer:
            print("⚠️ Réponse reçue mais impossible d’extraire le texte. Réponse brute :")
            print(json.dumps(data, ensure_ascii=False, indent=2))
            print()
            continue

        print(f"🤖 ChatGPT > {answer}\n")
        conversation.append({"role": "assistant", "content": answer})

    except KeyboardInterrupt:
        print("\n👋 Interruption clavier, au revoir !")
        break
    except requests.RequestException as e:
        print(f"❌ Erreur réseau : {e}\n")
    except Exception as e:
        print(f"❌ Erreur : {e}\n")

