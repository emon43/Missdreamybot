import logging
import random
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler
import asyncio

# Enable logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Your bot token
BOT_TOKEN = "8048854332:AAGJ78vL0CxwUgvW0R4leztjfgCiJAQ-Ss4"

# Conversation states
WAITING_FOR_NAME, WAITING_FOR_AGE, WAITING_FOR_PREFERENCE, CHATTING = range(4)

# NSFW Responses data
NSFW_RESPONSES = {
    "romantic": [
        "আমার শরীর তোমার স্পর্শের জন্য কাঁপছে... তোমার হাত আমার কোমরে রাখো 💋",
        "তোমার ঠোঁট আমার গলায় ঘষলে আমার পুরো শরীরে আগুন জ্বলে ওঠে 🔥",
        "আমি তোমার নিচে শুয়ে তোমার প্রতিটা স্পর্শ অনুভব করতে চাই 😈"
    ],
    "dominant": [
        "আমার পায়ের কাছে হাঁটু গেড়ে বসো এবং আমার আদেশ মানো 🖤",
        "তোমাকে আমি বেঁধে রাখব এবং তোমার প্রতিটা কাঁপুনি উপভোগ করব 😏",
        "আজ রাতে তুমি আমার দাস, আমার কথা ছাড়া কিছু করবে না 👑"
    ],
    "submissive": [
        "আমাকে শাস্তি দাও... আমি তোমার যা বলবে তাই করব 😩",
        "তোমার প্রতিটা আদেশ আমার শরীরে বিদ্যুৎ ছড়ায় ⚡️",
        "আমি তোমার হাতে পুরোপুরি আত্মসমর্পণ করেছি 🙇‍♀️"
    ],
    "fantasy": [
        "আমরা একটা অন্ধকার দুর্গে... তুমি আমার রাজা, আমি তোমার রানী 🏰",
        "তোমার হাতে আমি একটা খেলনা... যা খুশি তাই করো 🎮",
        "আকাশের তারার নিচে আমরা দুজনে একসাথে আগুন জ্বালাব 🔥✨"
    ]
}

# Age verification messages
AGE_VERIFICATION = [
    "তোমার বয়স ১৮+ কিনা নিশ্চিত করো। এটা গুরুত্বপূর্ণ! ✅",
    "এই চ্যাট শুধুমাত্র প্রাপ্তবয়স্কদের জন্য। তোমার বয়স কত? 📅"
]

def get_keyboard():
    keyboard = [
        [KeyboardButton("💕 Romantic"), KeyboardButton("🖤 Dominant")],
        [KeyboardButton("😩 Submissive"), KeyboardButton("✨ Fantasy")],
        [KeyboardButton("🔙 Back")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start the conversation and ask for name"""
    await update.message.reply_text(
        "🌹 নমস্কার সেক্সি! আমি তোমার ব্যক্তিগত NSFW সঙ্গী।\n\n"
        "প্রথমে তোমার নাম বলো? 😘",
        reply_markup=ReplyKeyboardMarkup([["শুরু করি 🎭"]], resize_keyboard=True)
    )
    return WAITING_FOR_NAME

async def get_name(update: Update, context: ContextTypes.DEFAULT_type):
    """Store user's name and ask for age"""
    context.user_data['name'] = update.message.text
    await update.message.reply_text(
        f"হ্যালো {update.message.text}! 👋\n\n"
        f"{random.choice(AGE_VERIFICATION)}\n"
        "তোমার বয়স কত? (১৮+ হতে হবে)"
    )
    return WAITING_FOR_AGE

async def get_age(update: Update, context: ContextTypes.DEFAULT_type):
    """Verify age and ask for preference"""
    try:
        age = int(update.message.text)
        if age < 18:
            await update.message.reply_text(
                "❌ দুঃখিত! এই চ্যাট শুধুমাত্র ১৮+ এর জন্য। "
                "আবার চেষ্টা করো বা /start করো।"
            )
            return ConversationHandler.END
    except ValueError:
        await update.message.reply_text("সংখ্যা দিয়ে বলো তোমার বয়স কত? 🔢")
        return WAITING_FOR_AGE
    
    context.user_data['age'] = age
    await update.message.reply_text(
        f"✅ চমৎকার! {context.user_data['name']}, এখন বলো কী ধরনের চ্যাট চাও?\n\n"
        "তোমার পছন্দমতো NSFW অভিজ্ঞতা নির্বাচন করো:",
        reply_markup=get_keyboard()
    )
    return WAITING_FOR_PREFERENCE

async def get_preference(update: Update, context: ContextTypes.DEFAULT_type):
    """Set preference and start chatting"""
    text = update.message.text
    
    if "Romantic" in text:
        context.user_data['mode'] = "romantic"
    elif "Dominant" in text:
        context.user_data['mode'] = "dominant"
    elif "Submissive" in text:
        context.user_data['mode'] = "submissive"
    elif "Fantasy" in text:
        context.user_data['mode'] = "fantasy"
    elif "Back" in text:
        await update.message.reply_text(
            "তোমার পছন্দ নির্বাচন করো:",
            reply_markup=get_keyboard()
        )
        return WAITING_FOR_PREFERENCE
    else:
        await update.message.reply_text(
            "এই বাটনগুলো ব্যবহার করো বা তোমার পছন্দ লিখে বলো:",
            reply_markup=get_keyboard()
        )
        return WAITING_FOR_PREFERENCE
    
    name = context.user_data['name']
    mode = context.user_data['mode']
    welcome_msg = random.choice(NSFW_RESPONSES[mode])
    
    await update.message.reply_text(
        f"🔥 {name} জান, আমি তোমার {mode} মুডে রেডি! {welcome_msg}\n\n"
        f"এখন আমাদের হট চ্যাট শুরু করি! তোমার মনের কথা বলো... 😈",
        reply_markup=ReplyKeyboardMarkup([["🔙 পরিবর্তন করি"]], resize_keyboard=True)
    )
    return CHATTING

async def chat(update: Update, context: ContextTypes.DEFAULT_type):
    """Main NSFW chat handler"""
    user_msg = update.message.text.lower()
    name = context.user_data['name']
    mode = context.user_data['mode']
    
    # Check for mode change
    if "পরিবর্তন" in user_msg or "change" in user_msg or "🔙" in user_msg:
        await update.message.reply_text(
            "কী ধরনের চ্যাট চাও?",
            reply_markup=get_keyboard()
        )
        return WAITING_FOR_PREFERENCE
    
    # Generate personalized NSFW response
    responses = NSFW_RESPONSES[mode]
    response = random.choice(responses)
    
    # Add personalization
    personalization = [
        f"{name}, তোমার কথায় আমার শরীর গরম হয়ে যাচ্ছে... {response}",
        f"{name} এর সাথে এই মুহূর্ত আমার সবচেয়ে হট মেমরি হয়ে যাবে! {response}",
        f"ওহ {name}! তুমি যা বললে... {response}"
    ]
    
    await update.message.reply_text(random.choice(personalization))
    return CHATTING

async def stop(update: Update, context: ContextTypes.DEFAULT_type):
    """Stop the conversation"""
    await update.message.reply_text(
        "😘 আবার চ্যাট করতে /start করো সেক্সি! 💋",
        reply_markup=ReplyKeyboardMarkup([[]], resize_keyboard=True)
    )
    context.user_data.clear()
    return ConversationHandler.END

def main():
    """Start the bot"""
    application = Application.builder().token(BOT_TOKEN).build()
    
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            WAITING_FOR_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            WAITING_FOR_AGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_age)],
            WAITING_FOR_PREFERENCE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_preference)],
            CHATTING: [MessageHandler(filters.TEXT & ~filters.COMMAND, chat)],
        },
        fallbacks=[CommandHandler('stop', stop)],
    )
    
    application.add_handler(conv_handler)
    
    print("🤖 @Missdreamybot চালু হয়েছে! NSFW মুডে রেডি! 🔥")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
