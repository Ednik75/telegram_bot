import json
import random

def charger_questions(chemin):
    with open(chemin, encoding="utf-8") as f:
        contenu = json.load(f)
    return contenu



def tirer_question(questions):
    return random.choice(questions)


questions = charger_questions("data/questions.json")
q = tirer_question(questions)
print(q["question"])