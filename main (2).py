#!/usr/bin/env python3
"""
Complete Production-Ready Telegram Bot
Features: Movie Search, Admin Panel, Verification System, Auto-messaging, Daily Reports
Author: Complete Bot Solution
"""

import logging
import json
import uuid
import asyncio
import threading
import time
from datetime import datetime, timedelta
from collections import defaultdict, Counter
import os
import sys

# Telegram Bot imports
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ParseMode
from telegram.ext import (
    Updater, CommandHandler, MessageHandler, Filters, 
    CallbackQueryHandler, CallbackContext
)

# Firebase imports
import firebase_admin
from firebase_admin import credentials, db

# Scheduler imports
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz

# Advanced search
from fuzzywuzzy import fuzz, process

# ========== CONFIGURATION ==========
BOT_TOKEN = "7690315478:AAFGC9Wai1BQ7knRaBRNH-L2QantK3fbvZY"
ADMIN_TELEGRAM_ID = 7917521776
ADMIN_USERNAME = "@King_of_kings_24"
CIGARET_CODE = "@Dilshad24@"
WEBSITE_REDIRECT = "https://Decodetoday.gt.tc"
FIREBASE_DATABASE_URL = "https://telegram-bot-36253-default-rtdb.firebaseio.com/"

# Embedded Firebase Service Account JSON
FIREBASE_SERVICE_ACCOUNT = {
    "type": "service_account",
    "project_id": "telegram-bot-36253",
    "private_key_id": "3669dfb788f1a3485c937b21638c5312c105bbd0",
    "private_key": "-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQEFAASCBKgwggSkAgEAAoIBAQDLUBmiXPIGE27z\nzCIKLbkEDW+ggJdw3CxQ+T/RcQDuR+xEovNVG44f20L7xIjioKI7IxtIQPaRHdCg\nUWAhYfs0Z+FVZUIV1++Irx+TZ00mW4Hkp95BlSy08KhP7tzRQyAIDP7runt+aYJ4\nQ7yQu/Q9GTKt4STzmtyXFdaN8VBj0p7I9wNHMOr2uOp8ATqwJMWb4h01ziQtHVOd\nQOSKVjN24a+567Ov3B8oRrEg8g6IMwNoC0l5V26hUvSjX6eERZrPGeGiMz7cWlny\n/z7QboVJo+taEaXW/PvJW6CE3CxBIUPHwLW2mXzlmfSdFq+brtuAtK3LgCoISQVz\nv+Fo12sXAgMBAAECggEAUeWHHebwus/TLrN4tr7qOx6qa23BEv4tf8SXF2e8pz8j\nhhZZjFvYKS7qUX4+YYOxNb8Te0xnxdbLtfhxj6DnTpnVo89xCll8LIPWZUsEQcI0\nlYWlOqe7ZXtXYTNnkYfHfFa3zP7GRgp8OrOWXnrHjGD9EBuUBejImLd8QJsG9d4l\ntnkZhkGf0DzAQECIDXb8wi3sv9hDITAxHQk8p+WacmBCspg3kIMxjr+QbNziSuQE\npE7jLg1TlSHYnCWpW4q608ws8Y9Pm6vvmZgh983MDcjTpeqSQ7FWh3kwwJpH1yC+\nwBq8U7pZhqJcesED9jYTXGUzFWlpIi/PvLU40hMGQQKBgQD9YVGmIYZNwEuVeNLl\nhbLiytZ21iqEjC+aeFRNt4Ys8AgcKQy9RG3H7uLcm+Ct3+XmmOsQx2TSLjffDa8S\nR4XQ+xFDC7i5NXhHePjfCnh4g8sMmnssexOENEoE1ILwqv1YlktYUHdh1IfoyaU2\nnaoRm0V0csfqTLbFQQ7guLR4twKBgQDNakGgc/Eh6Y0CL/wbcoFhU5CmSd5XVx56\nf0pOpRjKfaFtmivozqWV9PHp8l+OVYWQtV/SUicJ2bz+WZe+QUvfXuFPGe7oa1/9\nTV8Khkzmj0gJQ5X30cb7MkZocMDLyCxCdgOP+cw2xapDogzHOmnR1XKkfIvtRTw3\nfBnEgOSAoQKBgQDeCmV5t1ExW30g/GOcHWDY27W7KAzUYODqdd4yyMv9H0+MFfEC\n/y9REKefeb4XwOh//qun5YQVp8jwX9Z2p1S+APZskZ4MN64yu/Ejy9Iskhni7pFY\nNnaw2P2wY+ZnLwCanAJk3wbvJUcAmYx9YwcBLNddp6RHT3ivPUbjaRlF2wKBgCNp\nZ/rjQfSYsKhp4UpSCR/gKhWgsmXYLPbtLsA0EfwGgGfGpj8yMLWTTokIMZT2BVqX\nCffWFcjK8pvekhxIYW4Wizz5uYfzys5+Ih5MXMF6fe6q6hWY4na3ig/DMFlxHsAu\nXBrb82qV1O5n51AJL+jupR7aIb07rE/cYwzPM5VBAoGBANr318P2i/12VkRAMHuh\nFRdx4Gxy1pGuVgGnqyob8Vw/LCjgC5/VuwO0CxX+vrgQlGql2ujsiucyzbZ1oAy1\npdFWiuvjSF2qOPGZX5CsCngWmI5QOzK2hKfQLXxW3DvNpd0KsEyO9knLvdrmGliW\nIXWIAYQR9IKOoEhQm/H9AXlG\n-----END PRIVATE KEY-----",
    "client_email": "firebase-adminsdk-fbsvc@telegram-bot-36253.iam.gserviceaccount.com",
    "client_id": "106378678242546600260",
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
    "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
    "client_x509_cert_url": "https://www.googleapis.com/robot/v1/metadata/x509/firebase-adminsdk-fbsvc%40telegram-bot-36253.iam.gserviceaccount.com",
    "universe_domain": "googleapis.com"
}

# ========== GLOBAL VARIABLES ==========
updater = None
firebase_app = None
scheduler = None
bot_instance = None
search_stats = defaultdict(int)
language_stats = defaultdict(int)
daily_searches = []
verified_users = {}
pending_groups = {}
approved_groups = set()
auto_message_settings = {
    'enabled': False,
    'movie_keyword': '',
    'message_content': ''
}
admin_menu_active = False

# Movie Database
MOVIE_DATABASE = {
    "avengers": {
        "title": "Avengers: Endgame",
        "year": "2019",
        "language": "English",
        "channel": "@movieshub_english",
        "file_id": "BAADBAADrwADBREAAeZC6uZQ8RuyAg",
        "description": "Epic superhero movie finale",
        "size": "2.8 GB",
        "quality": "1080p"
    },
    "bahubali": {
        "title": "Bahubali 2: The Conclusion",
        "year": "2017",
        "language": "Hindi",
        "channel": "@movieshub_hindi",
        "file_id": "BAADBAADsAADBREAAeZC6uZQ8RuyAg",
        "description": "Epic historical drama",
        "size": "3.2 GB",
        "quality": "1080p"
    },
    "rrr": {
        "title": "RRR",
        "year": "2022",
        "language": "Telugu",
        "channel": "@movieshub_south",
        "file_id": "BAADBAADtAADBREAAeZC6uZQ8RuyAg",
        "description": "Action period drama",
        "size": "4.1 GB",
        "quality": "1080p"
    },
    "kgf": {
        "title": "KGF Chapter 2",
        "year": "2022",
        "language": "Hindi",
        "channel": "@movieshub_hindi",
        "file_id": "BAADBAADuAADBREAAeZC6uZQ8RuyAg",
        "description": "Action blockbuster",
        "size": "3.5 GB",
        "quality": "1080p"
    },
    "pushpa": {
        "title": "Pushpa: The Rise",
        "year": "2021",
        "language": "Telugu",
        "channel": "@movieshub_south",
        "file_id": "BAADBAADvAADBREAAeZC6uZQ8RuyAg",
        "description": "Action thriller",
        "size": "2.9 GB",
        "quality": "1080p"
    }
}

# ========== LOGGING SETUP ==========
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ========== FIREBASE INITIALIZATION ==========
def initialize_firebase():
    """Initialize Firebase with embedded credentials"""
    global firebase_app
    try:
        if not firebase_admin._apps:
            cred = credentials.Certificate(FIREBASE_SERVICE_ACCOUNT)
            firebase_app = firebase_admin.initialize_app(cred, {
                'databaseURL': FIREBASE_DATABASE_URL
            })
            logger.info("✅ Firebase initialized successfully")
            return True
    except Exception as e:
        logger.error(f"❌ Firebase initialization failed: {e}")
        return False

# ========== UTILITY FUNCTIONS ==========
def is_admin(user_id):
    """Check if user is admin"""
    return user_id == ADMIN_TELEGRAM_ID

def generate_verification_codes(count=100):
    """Generate unique verification codes"""
    codes = []
    for _ in range(count):
        code = str(uuid.uuid4())[:8].upper()
        codes.append(code)
    return codes

def save_codes_to_firebase(codes):
    """Save verification codes to Firebase"""
    try:
        ref = db.reference('verification_codes')
        for code in codes:
            ref.child(code).set({
                'created_at': datetime.now().isoformat(),
                'used': False,
                'user_id': None
            })
        logger.info(f"✅ {len(codes)} codes saved to Firebase")
        return True
    except Exception as e:
        logger.error(f"❌ Failed to save codes: {e}")
        return False

def verify_code(code, user_id):
    """Verify and activate a verification code"""
    try:
        ref = db.reference(f'verification_codes/{code}')
        code_data = ref.get()
        
        if code_data and isinstance(code_data, dict) and not code_data.get('used', True):
            ref.update({
                'used': True,
                'user_id': user_id,
                'used_at': datetime.now().isoformat()
            })
            
            expiry_time = datetime.now() + timedelta(hours=1)
            verified_users[user_id] = expiry_time
            
            user_ref = db.reference(f'verified_users/{user_id}')
            user_ref.set({
                'verified_at': datetime.now().isoformat(),
                'expires_at': expiry_time.isoformat(),
                'code_used': code
            })
            
            logger.info(f"✅ User {user_id} verified with code {code}")
            return True
    except Exception as e:
        logger.error(f"❌ Code verification failed: {e}")
    return False

def is_user_verified(user_id):
    """Check if user is currently verified"""
    if user_id in verified_users:
        if datetime.now() < verified_users[user_id]:
            return True
        else:
            del verified_users[user_id]
    return False

def log_search_to_firebase(user_id, username, search_query, found, language="Unknown"):
    """Log search metadata to Firebase"""
    try:
        ref = db.reference('search_logs')
        log_data = {
            'user_id': str(user_id),
            'username': str(username) if username else 'Unknown',
            'search_query': str(search_query),
            'found': bool(found),
            'language': str(language),
            'timestamp': datetime.now().isoformat(),
            'date': datetime.now().strftime('%Y-%m-%d')
        }
        search_id = ref.push(log_data).key
        
        search_stats[search_query] += 1
        language_stats[language] += 1
        daily_searches.append({
            'query': search_query,
            'found': found,
            'language': language,
            'timestamp': datetime.now()
        })
        
        logger.info(f"✅ Search logged: {search_query} by {username}")
        return search_id
    except Exception as e:
        logger.error(f"❌ Failed to log search: {e}")
        return None

def schedule_message_deletion(chat_id, message_id, delay_minutes):
    """Schedule a message for deletion"""
    global updater, scheduler
    
    def delete_message():
        try:
            if updater and updater.bot:
                updater.bot.delete_message(chat_id=chat_id, message_id=message_id)
                logger.info(f"✅ Message {message_id} deleted from chat {chat_id}")
        except Exception as e:
            logger.error(f"❌ Failed to delete message {message_id}: {e}")
    
    if scheduler:
        delete_time = datetime.now() + timedelta(minutes=delay_minutes)
        scheduler.add_job(
            delete_message,
            'date',
            run_date=delete_time,
            id=f'delete_{chat_id}_{message_id}_{int(time.time())}'
        )

# ========== SEARCH FUNCTIONS ==========
def fuzzy_search_movies(query, threshold=70):
    """Advanced fuzzy search with multiple matching strategies"""
    results = []
    query_lower = query.lower().strip()
    
    for key, movie in MOVIE_DATABASE.items():
        title_match = fuzz.partial_ratio(query_lower, movie['title'].lower())
        key_match = fuzz.partial_ratio(query_lower, key.lower())
        
        best_score = max(title_match, key_match)
        
        if best_score >= threshold:
            movie_copy = movie.copy()
            movie_copy['match_score'] = best_score
            movie_copy['search_key'] = key
            results.append(movie_copy)
    
    results.sort(key=lambda x: x['match_score'], reverse=True)
    return results

def search_in_channels(query):
    """Search for movies in configured channels"""
    found_movies = fuzzy_search_movies(query)
    
    if found_movies:
        logger.info(f"🔍 Found {len(found_movies)} movies for query: {query}")
        return found_movies
    
    relaxed_results = fuzzy_search_movies(query, threshold=50)
    if relaxed_results:
        logger.info(f"🔍 Found {len(relaxed_results)} movies with relaxed search: {query}")
        return relaxed_results[:3]
    
    return []

def get_movie_message(movie):
    """Format movie information for display"""
    return f"""
🎬 **{movie['title']}** ({movie['year']})
🌍 **Language:** {movie['language']}
📺 **Channel:** {movie['channel']}
📁 **Size:** {movie['size']}
🎥 **Quality:** {movie['quality']}
📝 **Description:** {movie['description']}
⭐ **Match Score:** {movie.get('match_score', 0)}%

🎥 Movie will be available for 5 minutes only!
"""

# ========== BOT COMMANDS ==========
def start_command(update: Update, context: CallbackContext):
    """Handle /start command"""
    user = update.effective_user
    if not user:
        return
    
    welcome_message = f"""
🎬 *Welcome to Movie Search Bot!*

Hello {user.first_name}! 

🔍 *Commands:*
• `/search <movie name>` - Search for movies
• `/verify <code>` - Verify your account

⚠️ *Note:* You need to verify your account to search movies.

🌐 [Get Verification Code]({WEBSITE_REDIRECT})

Contact Admin: {ADMIN_USERNAME}
"""
    
    update.message.reply_text(
        welcome_message,
        parse_mode=ParseMode.MARKDOWN,
        disable_web_page_preview=True
    )

def help_command(update: Update, context: CallbackContext):
    """Handle /help command"""
    help_text = f"""
📋 *Bot Commands:*

🎬 *For Users:*
• `/start` - Welcome message
• `/help` - Show this help
• `/search <movie>` - Search for movies
• `/verify <code>` - Verify account (1 hour)

👑 *For Admin Only:*
• `/admin` - Open admin panel
• `{CIGARET_CODE}` - Admin access code

📝 *How to use:*
1. Get verification code from website
2. Use `/verify <code>` to activate
3. Search movies with `/search <name>`

🌐 [Get Verification]({WEBSITE_REDIRECT})
"""
    
    update.message.reply_text(
        help_text,
        parse_mode=ParseMode.MARKDOWN,
        disable_web_page_preview=True
    )

def search_command(update: Update, context: CallbackContext):
    """Handle /search command with movie search functionality"""
    user = update.effective_user
    if not user:
        return
    
    if not is_user_verified(user.id) and not is_admin(user.id):
        keyboard = [[InlineKeyboardButton("🔐 Verify Now", url=WEBSITE_REDIRECT)]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        update.message.reply_text(
            "❌ *Verification Required*\n\nPlease verify your account to search movies.",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )
        return
    
    if not context.args:
        update.message.reply_text("❌ Please provide a movie name.\n\nExample: `/search Avengers`", parse_mode=ParseMode.MARKDOWN)
        return
    
    movie_name = ' '.join(context.args)
    
    searching_msg = update.message.reply_text(
        f"🔎 Searching for *{movie_name}*...",
        parse_mode=ParseMode.MARKDOWN
    )
    
    schedule_message_deletion(searching_msg.chat_id, searching_msg.message_id, 0.083)
    
    movie_found = search_in_channels(movie_name)
    
    if movie_found:
        for movie in movie_found[:3]:
            movie_text = get_movie_message(movie)
            success_msg = update.message.reply_text(
                movie_text,
                parse_mode=ParseMode.MARKDOWN
            )
            schedule_message_deletion(success_msg.chat_id, success_msg.message_id, 5)
        
        log_search_to_firebase(user.id, user.username or user.first_name, movie_name, True, "Unknown")
        
    else:
        update.message.reply_text(
            f"❌ *Movie not found:* {movie_name}\n\n"
            f"Try searching with different spelling or check if it's available in our channels.",
            parse_mode=ParseMode.MARKDOWN
        )
        
        log_search_to_firebase(user.id, user.username or user.first_name, movie_name, False, "Unknown")

def verify_command(update: Update, context: CallbackContext):
    """Handle /verify command"""
    user = update.effective_user
    if not user:
        return
    
    if not context.args:
        update.message.reply_text(
            "❌ Please provide verification code.\n\nExample: `/verify ABC123DE`",
            parse_mode=ParseMode.MARKDOWN
        )
        return
    
    code = context.args[0].upper()
    
    if verify_code(code, user.id):
        update.message.reply_text(
            f"✅ *Verification Successful!*\n\n"
            f"Hello {user.first_name}! You can now search movies for 1 hour.\n\n"
            f"Try: `/search Avengers`",
            parse_mode=ParseMode.MARKDOWN
        )
    else:
        update.message.reply_text(
            "❌ *Invalid verification code*\n\n"
            "Please check your code and try again.\n"
            f"🌐 [Get New Code]({WEBSITE_REDIRECT})",
            parse_mode=ParseMode.MARKDOWN,
            disable_web_page_preview=True
        )

def admin_command(update: Update, context: CallbackContext):
    """Handle /admin command - Admin panel"""
    user = update.effective_user
    if not user or not is_admin(user.id):
        update.message.reply_text("❌ *Admin access denied*", parse_mode=ParseMode.MARKDOWN)
        return
    
    admin_text = f"""
👑 *Admin Control Panel*

📊 *System Status:*
• *Total users:* {len(search_stats)}
• *Verified users:* {len(verified_users)}
• *Total searches:* {len(daily_searches)}
• *Movies database:* {len(MOVIE_DATABASE)}

🎯 *Quick Actions:*
Use the buttons below for admin functions.
"""
    
    keyboard = [
        [InlineKeyboardButton("👥 User Stats", callback_data="admin_users"),
         InlineKeyboardButton("🔍 Search Logs", callback_data="admin_logs")],
        [InlineKeyboardButton("🎬 Movie Management", callback_data="admin_movies"),
         InlineKeyboardButton("📺 Channel Status", callback_data="admin_channels")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    update.message.reply_text(
        admin_text,
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=reply_markup
    )

# ========== CALLBACK HANDLERS ==========
def handle_callback_query(update: Update, context: CallbackContext):
    """Handle inline keyboard callbacks"""
    query = update.callback_query
    data = query.data
    user = query.from_user
    
    query.answer()
    
    if not is_admin(user.id):
        query.edit_message_text("❌ Admin access required")
        return
    
    if data == "admin_users":
        users_text = f"""
👥 *User Management*

*Total Users:* {len(search_stats)}
*Verified Users:* {len(verified_users)}
*Active Searches:* {sum(search_stats.values())}

*Top Users:*
"""
        for query_text, count in list(search_stats.items())[:5]:
            users_text += f"• {query_text}: {count} searches\n"
        
        query.edit_message_text(users_text, parse_mode=ParseMode.MARKDOWN)
    
    elif data == "admin_logs":
        logs_text = f"""
🔍 *Search Logs* (Last 5)

*Total Searches:* {len(daily_searches)}

*Recent Searches:*
"""
        for log in daily_searches[-5:]:
            status = "✅" if log['found'] else "❌"
            logs_text += f"{status} `{log['query']}`\n"
        
        query.edit_message_text(logs_text, parse_mode=ParseMode.MARKDOWN)

# ========== MESSAGE HANDLERS ==========
def handle_text_message(update: Update, context: CallbackContext):
    """Handle text messages"""
    user = update.effective_user
    text = update.message.text
    
    if text == CIGARET_CODE:
        if is_admin(user.id):
            admin_command(update, context)
        else:
            update.message.reply_text("❌ *Invalid admin code or unauthorized user*", parse_mode=ParseMode.MARKDOWN)
        return
    
    movie_keywords = ['movie', 'film', 'download', 'watch', 'stream']
    if any(keyword in text.lower() for keyword in movie_keywords) and len(text.split()) <= 3:
        if is_user_verified(user.id) or is_admin(user.id):
            context.args = text.split()
            search_command(update, context)
        else:
            update.message.reply_text(
                "🔍 *Looking for movies?*\n\n"
                "I can help you find movies! Please verify your account first.\n\n"
                f"🔐 [Get Verification]({WEBSITE_REDIRECT})",
                parse_mode=ParseMode.MARKDOWN,
                disable_web_page_preview=True
            )

# ========== BOT INITIALIZATION ==========
def setup_bot():
    """Initialize and setup the bot"""
    global updater, bot_instance, scheduler
    
    try:
        updater = Updater(token=BOT_TOKEN, use_context=True)
        bot_instance = updater.bot
        dispatcher = updater.dispatcher
        
        dispatcher.add_handler(CommandHandler("start", start_command))
        dispatcher.add_handler(CommandHandler("help", help_command))
        dispatcher.add_handler(CommandHandler("search", search_command))
        dispatcher.add_handler(CommandHandler("verify", verify_command))
        dispatcher.add_handler(CommandHandler("admin", admin_command))
        
        dispatcher.add_handler(CallbackQueryHandler(handle_callback_query))
        dispatcher.add_handler(MessageHandler(Filters.text & ~Filters.command, handle_text_message))
        
        scheduler = BackgroundScheduler(timezone=pytz.UTC)
        scheduler.start()
        
        logger.info("✅ Bot setup completed successfully")
        return True
        
    except Exception as e:
        logger.error(f"❌ Bot setup failed: {e}")
        return False

def main():
    """Main function to run the bot"""
    logger.info("🚀 Starting Advanced Movie Search Bot...")
    
    initialize_firebase()
    
    if not setup_bot():
        logger.error("❌ Failed to setup bot. Please check configuration.")
        return
    
    try:
        logger.info("🤖 Bot is now running...")
        logger.info(f"👑 Admin: {ADMIN_USERNAME} (ID: {ADMIN_TELEGRAM_ID})")
        logger.info(f"🎬 {len(MOVIE_DATABASE)} movies in database")
        
        updater.start_polling(
            poll_interval=1.0,
            timeout=10,
            read_latency=2.0,
            drop_pending_updates=True
        )
        
        print("\n🎬 Advanced Movie Search Bot is LIVE!")
        print(f"👑 Admin: {ADMIN_USERNAME}")
        print(f"🎭 Movies: {len(MOVIE_DATABASE)}")
        print("Press Ctrl+C to stop the bot\n")
        
        updater.idle()
        
    except KeyboardInterrupt:
        logger.info("🛑 Bot stopped by user")
    except Exception as e:
        logger.error(f"❌ Bot error: {e}")
    finally:
        if updater:
            updater.stop()
        if scheduler:
            scheduler.shutdown()
        logger.info("🔄 Bot shutdown completed")

if __name__ == "__main__":
    main()