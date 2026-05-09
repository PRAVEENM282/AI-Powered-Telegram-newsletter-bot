import os
from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from .database import SessionLocal, User
from .newsletter import generate_newsletter

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Register a new user."""
    chat_id = update.effective_chat.id
    
    # Check if user already exists
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.chat_id == chat_id).first()
        if user:
            user.is_active = True
            db.commit()
            await update.message.reply_text("Welcome back! Your subscription is active again.")
            return
            
        # For simplicity in this assignment, we use default or test values for new users
        # unless they provide them. The test simulates this by direct DB insertion, 
        # but if triggered via chat, we'll prompt or use placeholders.
        if context.args and len(context.args) >= 2:
            college = context.args[0]
            program = " ".join(context.args[1:])
        else:
            college = os.getenv("DEFAULT_COLLEGE", "School of Engineering")
            program = os.getenv("DEFAULT_PROGRAM", "Computer Science")
            
        new_user = User(
            chat_id=chat_id,
            college=college,
            program=program,
            is_active=True
        )
        db.add(new_user)
        db.commit()
        await update.message.reply_text(f"Welcome! You are now subscribed. College: {college}, Program: {program}.")
    except Exception as e:
        print(f"Error in /start: {e}")
        await update.message.reply_text("There was an error registering you. Please try again.")
    finally:
        db.close()

async def unsubscribe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Deactivate a user's subscription."""
    chat_id = update.effective_chat.id
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.chat_id == chat_id).first()
        if user and user.is_active:
            user.is_active = False
            db.commit()
            await update.message.reply_text("You have been unsubscribed. You will no longer receive newsletters.")
        else:
            await update.message.reply_text("You are not currently subscribed.")
    except Exception as e:
        print(f"Error in /unsubscribe: {e}")
    finally:
        db.close()

async def send_newsletter(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Trigger the on-demand generation of the user's personalized newsletter."""
    chat_id = update.effective_chat.id
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.chat_id == chat_id).first()
        if not user or not user.is_active:
            await update.message.reply_text("You need to be subscribed to receive a newsletter. Use /start.")
            return
            
        await update.message.reply_text("Generating your personalized newsletter... This might take a moment.")
        newsletter_content = await generate_newsletter(user)
        await update.message.reply_text(newsletter_content, parse_mode='MarkdownV2')
    except Exception as e:
        print(f"Error in /newsletter: {e}")
        await update.message.reply_text("Sorry, there was an error generating your newsletter.")
    finally:
        db.close()

def get_bot_handlers():
    """Return a list of handlers to be added to the Application."""
    return [
        CommandHandler("start", start),
        CommandHandler("unsubscribe", unsubscribe),
        CommandHandler("newsletter", send_newsletter),
    ]
