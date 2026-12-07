#!/usr/bin/env python
# pylint: disable=unused-argument
# This program is dedicated to the public domain under the CC0 license.

import logging
import re
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes
from asgiref.sync import sync_to_async
import os
import django
from django.conf import settings as django_settings
from django.utils import timezone
from django.utils.timesince import timesince

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logging.getLogger("httpx").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)

# Set up the Django environment
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "main.settings")
django.setup()

from users.models import Channels, Subscription, Pricing, Settings, CustomUser
from website.models import Faq

settings = Settings.objects.get_or_create_settings()
BOT_TOKEN = settings.telegram_bot_token
website_url = django_settings.SITE_URL
admin_contact = "https://t.me/abubakarlawan112"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    keyboard = [
        [InlineKeyboardButton("📊 Check Subscription Status", callback_data="check_subscription")],
        [InlineKeyboardButton("📈 Subscribe To Channel", callback_data="channels_options")],
        [InlineKeyboardButton("🎓 Mentorship", callback_data="subscribe_to_education")],
        [InlineKeyboardButton("👤 Account Management", callback_data="account_management")],
        [InlineKeyboardButton("❓ FAQ", callback_data="faq")]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "🌟 Welcome to Forex.BB! 🌟\n\n"
        "We provide top-notch trading signals, educational content, and account management services to help you succeed in the forex market. 📈💹\n\n"
        "Please choose an option to continue:\n\n",
        reply_markup=reply_markup
    )

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    pattern = r'pay_options:\d+'
    faq_pattern = r'faq_\d+'
    sub_pattern = r'subscribe_to_channel:\d+'
    logger.info(f"Button pressed with callback data: {query.data}")
    if query.data == "check_subscription":
        await check_subscription(update, context)
    elif re.match(sub_pattern, query.data):
        await subscribe_to_channel(update, context)
    elif query.data == "account_management":
        await account_management(update, context)
    elif query.data == "channels_options":
        await channels_options(update, context)
    elif query.data == "subscribe_to_education":
        await subscribe_to_education(update, context)
    elif query.data == "subscribe_to_education":
        await channels_options(update, context)
    elif re.match(pattern, query.data):
        await pay_options(update, context)
    elif query.data == "back_home":
        await home(update, context)
    elif query.data == "back_plans":
        await channels_options(update, context)
    elif query.data == "faq":
        await faq(update, context)
    elif re.match(faq_pattern, query.data):
        await faq_answer(update, context)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("ℹ️ Use /start to interact with the Forex.BB bot.")

async def home(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    keyboard = [
        [InlineKeyboardButton("📊 Check Subscription Status", callback_data="check_subscription")],
        [InlineKeyboardButton("🔔 Subscribe to Signals", callback_data="channels_options")],
        [InlineKeyboardButton("🎓 Mentorship", callback_data="subscribe_to_education")],
        [InlineKeyboardButton("👤 Account Management", callback_data="account_management")],
        [InlineKeyboardButton("❓ FAQ", callback_data="faq")]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(
        "🌟 Welcome to Forex.BB! 🌟\n\n"
        "We provide top-notch trading signals, educational content, and account management services to help you succeed in the forex market. 📈💹\n\n"
        "Please choose an option to continue:\n\n",
        reply_markup=reply_markup
    )

async def check_subscription(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    sender = None
    if update.callback_query:
        query = update.callback_query
        sender = query.from_user
    elif update.message:
        sender = update.message.from_user
    
    if sender:
        telegram_username = sender['username']
        subscribers = await get_current_user(telegram_username)
        current_time = timezone.now()
        subscription_buttons = [
            [InlineKeyboardButton("🔔 Subscribe to Signals", callback_data="channels_options")],
            [InlineKeyboardButton("🎓 Enroll Mentorship", callback_data="subscribe_to_education")],
            [InlineKeyboardButton("🔙 Back", callback_data="back_home")]
        ]
        subscription_status = "🔔Subscriptions🔔 \nHere you can manage and view your subscriptions\n\n"
        if len(subscribers) > 0:
            for subscriber in subscribers:
                time_until_expiring = timesince(current_time, subscriber.expiring_on)
                channel_name = await sync_to_async(lambda: subscriber.channel.name)()
                subscription_status += f"✅ {channel_name} - You have {time_until_expiring} remaining on your subscription.\n\n"
        else:
            subscription_status = "⚠️ Your Telegram account is not linked to any subscription."
        
        if update.callback_query:
            await query.edit_message_text(subscription_status, reply_markup=InlineKeyboardMarkup(subscription_buttons))
        elif update.message:
            await update.message.reply_text(subscription_status, reply_markup=InlineKeyboardMarkup(subscription_buttons))

async def channels_options(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    channel_options = []
    channels = await get_channels(False)
    channels_message = "Our Channels\n\n"
    if channels:
        for channel in channels:
            option = [InlineKeyboardButton(f"{channel.name}", callback_data="subscribe_to_channel:{}".format(channel.id))]
            channels_message += f"{channel.name}: \n{channel.description}\n\n"
            channel_options.append(option)
    channel_options.append([InlineKeyboardButton("🔙 Back", callback_data="back_home")])
    channels_message += "Please select the channel you want to subscribe to:"
    if query:
        await query.edit_message_text(channels_message, reply_markup=InlineKeyboardMarkup(channel_options))
    else:
        await update.message.reply_text(channels_message, reply_markup=InlineKeyboardMarkup(channel_options))

async def subscribe_to_channel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    channel_id = query.data.split(":")[1]
    subscribe_options = []
    prices = await get_channel_prices(channel_id)
    if prices:
        for price in prices:
            option = [InlineKeyboardButton(f"{price.name} - ${price.price_percentage}", callback_data="pay_options:{}".format(price.id))]
            subscribe_options.append(option)
    subscribe_options.append([InlineKeyboardButton("🔙 Back", callback_data="back_home")])
    
    if query:
        await query.edit_message_text("Choose a subscription option:", reply_markup=InlineKeyboardMarkup(subscribe_options))
    else:
        await update.message.reply_text("Choose a subscription option:", reply_markup=InlineKeyboardMarkup(subscribe_options))
    
async def subscribe_to_education(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    subscribe_options = []

    price = await get_education_prices()
    if price:
        option = [InlineKeyboardButton(f"{price.name} - ${price.price_percentage}", callback_data="pay_options:{}".format(price.id))]
        subscribe_options.append(option)
        channel_description = await get_channel_description(price)
    else:
        channel_description = "No available education prices at the moment."

    subscribe_options.append([InlineKeyboardButton("🔙 Back", callback_data="back_home")])

    message_text = f"🎓Mentorship🎓\n\n{channel_description}"
    if query:
        await query.edit_message_text(message_text, reply_markup=InlineKeyboardMarkup(subscribe_options))
    else:
        await update.message.reply_text(message_text, reply_markup=InlineKeyboardMarkup(subscribe_options))

async def pay_options(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    data = query.data.split(":")  # Split the callback_data by ":" to extract parameters
    action = data[0]
    additional_param = data[1]
    price = await get_selected_price(additional_param)
    payment_options = [
        [InlineKeyboardButton("💳 Checkout", url="{}/checkout/{}".format(website_url, price.id, price.id))],
        [InlineKeyboardButton("🔙 Back", callback_data="back_plans")]
    ]
    await query.edit_message_text("Proceed to the checkout page to pay for the {} package @ ${}:".format(price.name, price.price_percentage), reply_markup=InlineKeyboardMarkup(payment_options))

async def account_management(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    payment_options = [
        [InlineKeyboardButton("📞 Contact Admin", url=admin_contact)],
        [InlineKeyboardButton("🔙 Back", callback_data="back_home")]
    ]
    message_text = "For account management inquiries, please contact our admin by clicking the button below."

    if update.callback_query:
        query = update.callback_query
        await query.edit_message_text(message_text, reply_markup=InlineKeyboardMarkup(payment_options))
    elif update.message:
        await update.message.reply_text(message_text, reply_markup=InlineKeyboardMarkup(payment_options))

async def faq(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    faqs = await get_faqs()
    faq_questions = []
    if faqs:
        for faq in faqs:
            option = [InlineKeyboardButton(f"{faq.question}", callback_data=f"faq_{faq.id}")]
            faq_questions.append(option)
        faq_questions.append([InlineKeyboardButton("🔙 Back", callback_data="back_home")])
        if update.callback_query:
            query = update.callback_query
            await query.edit_message_text("Frequently Asked Questions (FAQs):\n\nChoose a question to get an answer:", reply_markup=InlineKeyboardMarkup(faq_questions))
        elif update.message:
            await update.message.reply_text("Frequently Asked Questions (FAQs):\n\nChoose a question to get an answer:", reply_markup=InlineKeyboardMarkup(faq_questions))
    else:
        await update.callback_query.edit_message_text("No FAQs available at the moment.")

async def faq_answer(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    faq_id = query.data.split("_")[1]
    faq = await get_faq(faq_id)
    
    if faq:
        message_text = f"Q: {faq.question}\n\nA: {faq.answer}"
        await query.edit_message_text(message_text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="faq")]]))
    else:
        await query.edit_message_text("Sorry, I couldn't find the answer to that question.")

async def check_subscription_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await check_subscription(update, context)

async def subscribe_to_channel_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await subscribe_to_channel(update, context)

async def subscribe_to_education_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await subscribe_to_education(update, context)

async def channels_options_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await channels_options(update, context)

async def account_management_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await account_management(update, context)

async def faq_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await faq(update, context)

async def faq_answer_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await faq_answer(update, context)

@sync_to_async
def get_faqs():
    try:
        return list(Faq.objects.all())
    except:
        return None

@sync_to_async
def get_faq(faq_id):
    try:
        return Faq.objects.get(id=faq_id)
    except:
        return None
    
async def get_current_user(telegram_username):
    try:
        return await sync_to_async(list)(Subscription.objects.filter(user__username__icontains=telegram_username))
    except Exception as e:
        print(f"Error fetching current user: {e}")
        return []
    
@sync_to_async
def get_channels(education):
    try:
        return list(Channels.objects.filter(education=education))
    except:
        return None
    
@sync_to_async
def get_education_prices():
    try:
        return Pricing.objects.filter(channel__education=True).first()
    except:
        return None
    
@sync_to_async
def get_channel_description(price):
    try:
        return price.channel.description
    except AttributeError:
        return "Channel description not available."
    
@sync_to_async
def get_channel_prices(channel_id):
    try:
        return list(Pricing.objects.filter(channel__id=channel_id))
    except:
        return None
    
@sync_to_async
def get_prices():
    try:
        return list(Pricing.objects.all())
    except:
        return None

@sync_to_async
def get_selected_price(price_id):
    try:
        return Pricing.objects.get(id=price_id)
    except:
        None

def main() -> None:
    """Run the bot."""
    application = Application.builder().token(BOT_TOKEN).build()

    # Add CommandHandlers for slash commands
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("check_subscription", check_subscription_command))
    application.add_handler(CommandHandler("subscribe_to_channel", subscribe_to_channel_command))
    application.add_handler(CommandHandler("subscribe_to_education", subscribe_to_education_command))
    application.add_handler(CommandHandler("channels_options", channels_options_command))
    application.add_handler(CommandHandler("account_management", account_management_command))
    application.add_handler(CommandHandler("faq", faq_command))
    application.add_handler(CommandHandler("faq_answer", faq_answer_command))

    # Add CallbackQueryHandler
    application.add_handler(CallbackQueryHandler(button))

    # Run the bot until the user presses Ctrl-C
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
