import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from bot.handlers import commande_quiz


from bot.database import init_db, lire_score

# Lit le fichier .env et met son contenu dans les variables d'environnement
load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")


# Fonction appelée quand l'utilisateur envoie /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Bienvenue sur CodeRoute BF ! Entraîne-toi au code de la route."
    )
async def aide(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Besoin d'aide ? Voici quelques commandes disponibles : /start, /aide, /score, /quiz"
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
    init_db()  # Initialise la base de données si nécessaire
    if not TOKEN:
        raise SystemExit("BOT_TOKEN introuvable : vérifie ton fichier .env")

    # Construit l'application du bot avec ton token
    app = ApplicationBuilder().token(TOKEN).build()

    # Relie la commande /start à la fonction start
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("aide", aide))
    app.add_handler(CommandHandler("score", score))
    app.add_handler(CommandHandler("quiz", commande_quiz))

    # Le bot interroge Telegram en boucle pour recevoir les messages
    app.run_polling()


# Ce bloc ne s'exécute que si on lance ce fichier directement
if __name__ == "__main__":
    main()