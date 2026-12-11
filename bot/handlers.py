from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

from bot.quiz import charger_questions, tirer_question

CHEMIN_QUESTIONS = "data/questions.json"


async def commande_quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # 1. Charger les questions et en tirer une au hasard
    questions = charger_questions(CHEMIN_QUESTIONS)
    question = tirer_question(questions)

    # 2. Construire les boutons : un par choix de question["choix"]
    #    Chaque bouton : InlineKeyboardButton(texte, callback_data="rep:<id>:<numéro>")
    boutons = []
    for numero, texte in enumerate(question["choix"]):
        boutons.append([InlineKeyboardButton(texte, callback_data=f"rep:{question['id']}:{numero}")])

    # 3. Envoyer la question avec le clavier
    clavier = InlineKeyboardMarkup(boutons)
    await update.message.reply_text(question["question"], reply_markup=clavier)