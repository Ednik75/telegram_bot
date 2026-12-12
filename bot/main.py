import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
)

from bot.database import init_db, lire_score
from bot.handlers import commande_quiz, question_suivante, reponse_bouton

# Lit le fichier .env et met son contenu dans les variables d'environnement
load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Bienvenue sur CodeRoute BF ! Entraîne-toi au code de la route. Envoie /quiz pour commencer."
    )


async def aide(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Commandes disponibles :\n/start\n/quiz\n/score\n/aide"
    )


async def score(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    nom = update.message.from_user.first_name
    resultat = lire_score(user_id)
    if resultat is None:
        await update.message.reply_text(f"{nom}, tu n'as pas encore de score.")
    else:
        bonnes_reponses, total_reponses = resultat
        await update.message.reply_text(
            f"{nom}, ton score est de {bonnes_reponses}/{total_reponses} bonnes réponses."
        )


def main():
    init_db()  # Crée la table des scores si nécessaire
    if not TOKEN:
        raise SystemExit("BOT_TOKEN introuvable : vérifie ton fichier .env")

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(reponse_bouton, pattern="^rep:"))
    app.add_handler(CallbackQueryHandler(question_suivante, pattern="^suivant$"))
    app.add_handler(CommandHandler("aide", aide))
    app.add_handler(CommandHandler("score", score))
    app.add_handler(CommandHandler("quiz", commande_quiz))
    # Les clics sur les boutons dont le callback_data commence par "rep:"
    app.add_handler(CallbackQueryHandler(reponse_bouton, pattern="^rep:"))

    app.run_polling()


if __name__ == "__main__":
    main()