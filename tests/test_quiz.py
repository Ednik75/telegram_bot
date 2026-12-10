from bot.quiz import charger_questions, tirer_question, verifier_reponse

CHEMIN = "data/questions.json"


def test_bonne_reponse():
    questions = charger_questions(CHEMIN)
    q = questions[0]
    assert verifier_reponse(q, 2) == True

def test_mauvaise_reponse():
    questions = charger_questions(CHEMIN)
    q = questions[0]
    assert verifier_reponse(q, 0) == False

    