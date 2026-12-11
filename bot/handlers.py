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


async def commande_quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/quiz : envoie une question au hasard avec un bouton par choix."""
    questions = charger_questions(CHEMIN_QUESTIONS)
    question = tirer_question(questions)

    boutons = []
    for numero, texte in enumerate(question["choix"]):
        # callback_data : "rep:<id de la question>:<numéro du choix>"
        boutons.append(
            [InlineKeyboardButton(texte, callback_data=f"rep:{question['id']}:{numero}")]
        )

    clavier = InlineKeyboardMarkup(boutons)
    await update.message.reply_text(question["question"], reply_markup=clavier)


async def reponse_bouton(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Appelée quand l'utilisateur clique sur un bouton de réponse."""
    query = update.callback_query
    await query.answer()  # dit à Telegram que le clic est bien reçu

    # "rep:3:1" -> id_question = 3, index_choisi = 1 (on convertit en nombres)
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

    # On enregistre le résultat dans la base (scores)
    utilisateur = query.from_user
    enregistrer_reponse(utilisateur.id, utilisateur.first_name, est_correcte)

    if est_correcte:
        verdict = "✅ Bonne réponse !"
    else:
        bonne = question["choix"][question["bonne_reponse"]]
        verdict = f"❌ Mauvaise réponse.\nLa bonne réponse était : {bonne}"

    texte = f"{question['question']}\n\n{verdict}\n\n{question['explication']}"
    # Sans reply_markup, les boutons disparaissent : on ne peut pas répondre deux fois
    await query.edit_message_text(texte)