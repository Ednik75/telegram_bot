import json
import random
import logging

logger = logging.getLogger(__name__)


def charger_questions(chemin):
    try:
        with open(chemin, encoding="utf-8") as f:
            contenu = json.load(f)
        return contenu
    except FileNotFoundError:
        logger.error("Fichier introuvable : %s", chemin)
        raise
    except json.JSONDecodeError:
        logger.error("Fichier JSON mal formé : %s", chemin)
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
def tirer_questions(questions, n):
    """Tire n questions différentes (ou moins s'il y en a moins que n)."""
    return random.sample(questions, min(n, len(questions)))