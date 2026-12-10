import json


def charger_questions(chemin):
    with open(chemin, encoding="utf-8") as f:
        contenu = json.load(f)
    return contenu


print(len(charger_questions("data/questions.json")))