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
from bot.handlers import (
    commande_partie,
    commande_quiz,
    partie_suivante,
    question_suivante,
    rejouer,
    reponse_bouton,
    reponse_partie,
)

# Lit le fichier .env et met son contenu dans les variables d'environnement
load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Bienvenue sur CodeRoute BF ! Entraîne-toi au code de la route.\n"
        "Envoie /quiz pour une question, ou /partie pour une série de 10 questions."
    )


async def aide(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Commandes disponibles :\n"
        "/start : message de bienvenue\n"
        "/quiz : une question\n"
        "/partie : une série de 10 questions\n"
        "/score : ton score\n"
        "/aide : cette aide"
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

    # Commandes
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("aide", aide))
    app.add_handler(CommandHandler("score", score))
    app.add_handler(CommandHandler("quiz", commande_quiz))
    app.add_handler(CommandHandler("partie", commande_partie))

    # Boutons de /quiz (réponses "rep:..." et bouton "suivant")
    app.add_handler(CallbackQueryHandler(reponse_bouton, pattern="^rep:"))
    app.add_handler(CallbackQueryHandler(question_suivante, pattern="^suivant$"))

    # Boutons de /partie (réponses "pr:...", "p_suivant" et "p_rejouer")
    app.add_handler(CallbackQueryHandler(reponse_partie, pattern="^pr:"))
    app.add_handler(CallbackQueryHandler(partie_suivante, pattern="^p_suivant$"))
    app.add_handler(CallbackQueryHandler(rejouer, pattern="^p_rejouer$"))

    app.run_polling()


if __name__ == "__main__":
    main()