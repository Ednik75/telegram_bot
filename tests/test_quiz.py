import pytest
import json

from bot.quiz import charger_questions, tirer_question, trouver_question_par_id, verifier_reponse
from bot.quiz import charger_questions, tirer_question, verifier_reponse, trouver_question_par_id
CHEMIN = "data/questions.json"


def test_bonne_reponse():
    questions = charger_questions(CHEMIN)
    q = questions[0]
    assert verifier_reponse(q, 2) == True

def test_mauvaise_reponse():
    questions = charger_questions(CHEMIN)
    q = questions[0]
    assert verifier_reponse(q, 0) == False


def test_chaque_question_a_4_choix():
    questions = charger_questions(CHEMIN)
    for q in questions:
        assert len(q["choix"]) == 4

def test_index_bonne_reponse_valide():
    questions = charger_questions(CHEMIN)
    for q in questions:
        index_bonne_reponse = q["bonne_reponse"]
        assert 0 <= index_bonne_reponse < len(q["choix"])

def test_id_uniques():
    questions = charger_questions(CHEMIN)
    ids = [q["id"] for q in questions]
    assert len(ids) == len(set(ids)), "Les IDs des questions ne sont pas uniques"

def test_trouver_question_existante():
    questions = charger_questions(CHEMIN)
    resultat = trouver_question_par_id(questions, 3)
    assert resultat["id"] == 3

def test_trouver_question_inexistante():
    questions = charger_questions(CHEMIN)
    resultat = trouver_question_par_id(questions, 999)
    assert resultat is None


def test_fichier_manquant():
    with pytest.raises(FileNotFoundError):
        charger_questions("data/inexistant.json")

def test_json_invalide(tmp_path):
    fichier = tmp_path / "casse.json"
    fichier.write_text("[{", encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        charger_questions(str(fichier))