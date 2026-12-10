import json
import random

def charger_questions(chemin):
    with open(chemin, encoding="utf-8") as f:
        contenu = json.load(f)
    return contenu



def tirer_question(questions):
    return random.choice(questions)


def verifier_reponse(question, index_choisi):
    return question["bonne_reponse"] == index_choisi

questions = charger_questions("data/questions.json")
q = questions[0]
print(verifier_reponse(q, 2))
print(verifier_reponse(q, 0))