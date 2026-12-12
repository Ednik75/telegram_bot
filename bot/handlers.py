from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

from bot.database import enregistrer_reponse
from bot.quiz import (
    charger_questions,
    tirer_question,
    tirer_questions,
    trouver_question_par_id,
    verifier_reponse,
)

CHEMIN_QUESTIONS = "data/questions.json"
NB_QUESTIONS_PARTIE = 10


# ---------------------------------------------------------------------------
# /quiz : une question isolée
# ---------------------------------------------------------------------------


async def envoyer_question(message):
    """Tire une question et l'envoie avec ses boutons, dans le chat de `message`."""
    questions = charger_questions(CHEMIN_QUESTIONS)
    question = tirer_question(questions)

    boutons = []
    for numero, texte in enumerate(question["choix"]):
        # callback_data : "rep:<id de la question>:<numéro du choix>"
        boutons.append(
            [InlineKeyboardButton(texte, callback_data=f"rep:{question['id']}:{numero}")]
        )

    clavier = InlineKeyboardMarkup(boutons)
    await message.reply_text(question["question"], reply_markup=clavier)


async def commande_quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/quiz : le message est celui que l'utilisateur vient d'envoyer."""
    await envoyer_question(update.message)


async def question_suivante(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Clic sur « Question suivante » : le message est celui qui porte le bouton."""
    query = update.callback_query
    await query.answer()
    await envoyer_question(query.message)


async def reponse_bouton(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Appelée quand l'utilisateur clique sur un bouton de réponse de /quiz."""
    query = update.callback_query
    await query.answer()

    _, id_question, index_choisi = query.data.split(":")
    id_question = int(id_question)
    index_choisi = int(index_choisi)

    questions = charger_questions(CHEMIN_QUESTIONS)
    question = trouver_question_par_id(questions, id_question)
    if question is None:
        await query.edit_message_text(
            "Cette question n'existe plus. Envoie /quiz pour en avoir une nouvelle."
        )
        return

    est_correcte = verifier_reponse(question, index_choisi)

    utilisateur = query.from_user
    enregistrer_reponse(utilisateur.id, utilisateur.first_name, est_correcte)

    if est_correcte:
        verdict = "✅ Bonne réponse !"
    else:
        bonne = question["choix"][question["bonne_reponse"]]
        verdict = f"❌ Mauvaise réponse.\nLa bonne réponse était : {bonne}"

    texte = f"{question['question']}\n\n{verdict}\n\n{question['explication']}"

    # Un seul bouton sous le résultat : il lance la question suivante
    clavier = InlineKeyboardMarkup(
        [[InlineKeyboardButton("➡️ Question suivante", callback_data="suivant")]]
    )
    await query.edit_message_text(texte, reply_markup=clavier)


# ---------------------------------------------------------------------------
# /partie : une série de 10 questions
# ---------------------------------------------------------------------------


def clavier_partie(question):
    """Un bouton par choix ; le callback_data commence par 'pr:' (réponse de partie)."""
    boutons = []
    for numero, texte in enumerate(question["choix"]):
        boutons.append(
            [InlineKeyboardButton(texte, callback_data=f"pr:{question['id']}:{numero}")]
        )
    return InlineKeyboardMarkup(boutons)


async def envoyer_question_partie(message, context):
    """Envoie la question en cours de la partie, avec son numéro (ex. 3/10)."""
    partie = context.user_data["partie"]
    questions = charger_questions(CHEMIN_QUESTIONS)
    question = trouver_question_par_id(questions, partie["ids"][partie["position"]])
    numero = partie["position"] + 1
    total = len(partie["ids"])
    texte = f"Question {numero}/{total}\n\n{question['question']}"
    await message.reply_text(texte, reply_markup=clavier_partie(question))


async def demarrer_partie(message, context):
    """Tire 10 questions différentes, remet les compteurs à zéro, envoie la première."""
    questions = charger_questions(CHEMIN_QUESTIONS)
    tirees = tirer_questions(questions, NB_QUESTIONS_PARTIE)
    context.user_data["partie"] = {
        "ids": [q["id"] for q in tirees],
        "position": 0,
        "bonnes": 0,
    }
    await envoyer_question_partie(message, context)


async def commande_partie(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/partie : commence une partie de 10 questions."""
    await demarrer_partie(update.message, context)


async def reponse_partie(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Clic sur une réponse pendant une partie."""
    query = update.callback_query
    await query.answer()

    _, id_question, index_choisi = query.data.split(":")
    id_question = int(id_question)
    index_choisi = int(index_choisi)

    partie = context.user_data.get("partie")
    # On ne compte la réponse que si c'est bien la question EN COURS
    if (
        partie is None
        or partie["position"] >= len(partie["ids"])
        or partie["ids"][partie["position"]] != id_question
    ):
        await query.edit_message_text(
            "Cette question n'est plus d'actualité. Envoie /partie pour une nouvelle partie."
        )
        return

    questions = charger_questions(CHEMIN_QUESTIONS)
    question = trouver_question_par_id(questions, id_question)
    if question is None:
        await query.edit_message_text(
            "Cette question n'existe plus. Envoie /partie pour une nouvelle partie."
        )
        return

    est_correcte = verifier_reponse(question, index_choisi)

    utilisateur = query.from_user
    enregistrer_reponse(utilisateur.id, utilisateur.first_name, est_correcte)

    partie["position"] += 1
    if est_correcte:
        partie["bonnes"] += 1

    if est_correcte:
        verdict = "✅ Bonne réponse !"
    else:
        bonne = question["choix"][question["bonne_reponse"]]
        verdict = f"❌ Mauvaise réponse.\nLa bonne réponse était : {bonne}"
    texte = f"{question['question']}\n\n{verdict}\n\n{question['explication']}"

    total = len(partie["ids"])
    if partie["position"] < total:
        bouton = InlineKeyboardButton("➡️ Question suivante", callback_data="p_suivant")
    else:
        texte += f"\n\n🏁 Partie terminée : {partie['bonnes']}/{total}"
        bouton = InlineKeyboardButton("🔁 Rejouer", callback_data="p_rejouer")

    await query.edit_message_text(texte, reply_markup=InlineKeyboardMarkup([[bouton]]))


async def partie_suivante(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Clic sur « Question suivante » pendant une partie."""
    query = update.callback_query
    await query.answer()
    partie = context.user_data.get("partie")
    if partie is None or partie["position"] >= len(partie["ids"]):
        await query.message.reply_text(
            "Aucune partie en cours. Envoie /partie pour en commencer une."
        )
        return
    await envoyer_question_partie(query.message, context)


async def rejouer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Clic sur « Rejouer » à la fin d'une partie."""
    query = update.callback_query
    await query.answer()
    await demarrer_partie(query.message, context)

