from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

from bot.database import enregistrer_reponse
from bot.quiz import (
    charger_questions,
    tirer_question,
    trouver_question_par_id,
    verifier_reponse,
)

CHEMIN_QUESTIONS = "data/questions.json"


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
    """Appelée quand l'utilisateur clique sur un bouton de réponse."""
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