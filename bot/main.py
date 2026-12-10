import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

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
        "Besoin d'aide ? Voici quelques commandes disponibles : /start, /aide"
    )


def main():
    if not TOKEN:
        raise SystemExit("BOT_TOKEN introuvable : vérifie ton fichier .env")

    # Construit l'application du bot avec ton token
    app = ApplicationBuilder().token(TOKEN).build()

    # Relie la commande /start à la fonction start
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("aide", aide))

    # Le bot interroge Telegram en boucle pour recevoir les messages
    app.run_polling()


# Ce bloc ne s'exécute que si on lance ce fichier directement
if __name__ == "__main__":
    main()