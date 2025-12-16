#!/usr/bin/env python3
import os
import json
import requests

def generate_football_questions():
    """Génère 10 questions sur le football via ChatGPT."""
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print('❌ OPENAI_API_KEY non définie')
        print('Définis-la avec: export OPENAI_API_KEY="ta-clé"')
        return None

    url = 'https://api.openai.com/v1/responses'
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {api_key}',
    }

    system_prompt = (
        'Tu génères 10 questions QCM courtes en français sur un thème donné. '
        'Réponds uniquement en JSON, format: {"questions": [ {"question": str, "options": [str,str,str,str], "answer": str } ] }. '
        'Pas de texte hors JSON.'
    )

    user_prompt = (
        'Thème: Football. Donne 10 questions, 4 options, une seule bonne réponse. '
        'La bonne réponse doit être l\'une des options.'
    )

    payload = {
        'model': 'gpt-4.1-mini',
        'input': [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_prompt},
        ],
    }

    print('🔄 Génération de questions sur le football...')
    
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        
        if resp.status_code >= 400:
            print(f'❌ Erreur HTTP {resp.status_code}')
            print(resp.text)
            return None
        
        data = resp.json()
        
        # Extract output_text
        output_text = ''
        if isinstance(data.get('output_text'), str) and data['output_text'].strip():
            output_text = data['output_text'].strip()
        else:
            out = data.get('output', [])
            texts = []
            if isinstance(out, list):
                for item in out:
                    content = item.get('content', [])
                    if isinstance(content, list):
                        for block in content:
                            if block.get('type') == 'output_text' and isinstance(block.get('text'), str):
                                texts.append(block['text'])
            if texts:
                output_text = '\n'.join(t.strip() for t in texts if t.strip())
        
        if not output_text:
            print('❌ Impossible d\'extraire le texte')
            return None
            
        # Parse JSON
        parsed = json.loads(output_text)
        questions = parsed.get('questions', [])
        
        if not questions:
            print('❌ Aucune question trouvée')
            return None
        
        print(f'✅ {len(questions)} questions générées!\n')
        
        # Affichage formaté
        for i, q in enumerate(questions, 1):
            print(f'Question {i}: {q["question"]}')
            for opt in q['options']:
                marker = '✓' if opt == q['answer'] else ' '
                print(f'  [{marker}] {opt}')
            print()
        
        return questions
        
    except Exception as e:
        print(f'❌ Erreur: {e}')
        return None


if __name__ == '__main__':
    generate_football_questions()
