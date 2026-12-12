import json
import random


def charger_questions(chemin):
    try:
        with open(chemin, encoding="utf-8") as f:
            contenu = json.load(f)
        return contenu
    except FileNotFoundError:
        print("Fichier introuvable :", chemin)
        raise
    except json.JSONDecodeError:
        print("Fichier JSON mal formé :", chemin)
        raise



def tirer_question(questions):
    return random.choice(questions)


def verifier_reponse(question, index_choisi):
    return question["bonne_reponse"] == index_choisi


def trouver_question_par_id(questions, id_question):
    for question in questions:
        if question["id"] == id_question:
            return question
    return None