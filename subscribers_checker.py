import os
import django
import asyncio
from datetime import datetime, timezone
from asgiref.sync import sync_to_async
from telethon import TelegramClient
from telethon.tl.functions.channels import InviteToChannelRequest
from telethon.tl.types import PeerChannel, InputPeerUser
from telethon.errors.rpcerrorlist import UserIsBlockedError

# Set up the Django environment
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "main.settings")
django.setup()
from django.conf import settings as django_settings
from users.models import Channels, CustomUser, Subscription, Settings
from allauth.socialaccount.models import SocialAccount

@sync_to_async
def get_channels():
    try:
        return list(Channels.objects.all())
    except:
        return None    

settings = Settings.objects.get_or_create_settings()
api_id = settings.telegram_api
api_hash = settings.telegram_api_hash
bot_token = settings.telegram_bot_token

# Create the Telegram clients
user_client = TelegramClient(settings.telegram_session_name, api_id, api_hash)
bot_client = TelegramClient(settings.telegram_bot_session_name, api_id, api_hash)

async def ensure_client_connected(client):
    if not client.is_connected():
        print("Client is not connected. Attempting to reconnect...")
        await client.connect()
        if not await client.is_user_authorized():
            await client.start()
        print("Client reconnected.")

async def user_login():
    await ensure_client_connected(user_client)
    await ensure_client_connected(bot_client)
    me = await user_client.get_me()
    print(f"Logged in as {me.username}")

def get_telegram_user_id(user_id):
    """
    Retrieve the Telegram user ID from the SocialAccount model for a specific user.
    """
    try:
        social_account = SocialAccount.objects.get(user_id=user_id, provider='telegram')
        return int(social_account.uid)  # This is the Telegram user ID
    except SocialAccount.DoesNotExist:
        return None

@sync_to_async
def get_subscription_data(channel):
    """
    Retrieve user IDs and their subscription expiration dates from CustomUser.
    """
    subscriptions = Subscription.objects.filter(channel=channel)
    subscription_data = {}

    for sub in subscriptions:
        # Retrieve the Telegram user ID from the social account
        telegram_user_id = get_telegram_user_id(sub.user.id)
        if telegram_user_id:
            subscription_data[telegram_user_id] = sub.expiring_on
    
    return subscription_data

async def get_all_participants(channel_entity):
    participants = []
    async for participant in user_client.iter_participants(channel_entity):
        participants.append(participant.id)
    return participants

async def send_message(user_id, message):
    try:
        await bot_client.send_message(InputPeerUser(user_id, 0), message)
    except UserIsBlockedError:
        print(f"User {user_id} has blocked the bot, sending message using user client.")
        await user_client.send_message(InputPeerUser(user_id, 0), message)
    except Exception as e:
        print(f"Failed to send message to user {user_id}: {e}")

async def check_subscriptions(subscription_data, channel_entity, channel_invite_link):
    # Get the current date and time as timezone-aware
    now = datetime.now(timezone.utc)
    print(subscription_data)
    
    all_participants = await get_all_participants(channel_entity)
    
    for user_id, expiration_date in list(subscription_data.items()):  # Use list() to iterate over a copy
        # Ensure expiration_date is timezone-aware
        if expiration_date.tzinfo is None:
            expiration_date = expiration_date.replace(tzinfo=timezone.utc)

        days_remaining = (expiration_date - now).days
        print(days_remaining)  # For debugging
        
        if days_remaining <= 0:
            # Remove user if subscription has expired
            if user_id in all_participants:
                try:
                    await user_client.kick_participant(channel_entity, user_id)
                    all_participants.remove(user_id)
                    del subscription_data[user_id]
                    await send_message(user_id, f"⚠️ **Subscription Expired!** ⚠️\n\nYour subscription has ended and you have been removed from the channel. To keep enjoying our content, please consider resubscribing. We’d love to have you back! \n\nYou can resubscribe via our [bot]({django_settings.TELEGRAM_PUBLIC_BOT_URL}) or check out our [website]({django_settings.SITE_URL}). Thanks for being with us!")
                except Exception as e:
                    print(f"Failed to remove user {user_id}: {e}")
            
        elif days_remaining == 1:
            # Notify user that their subscription expires today
            await send_message(user_id, f"⏳**Subscription Expires Today!**⏳\n\nThis is a reminder that your subscription expires today. To avoid being removed from the channel, please resubscribe as soon as possible.\n\nResubscribe through our [bot]({django_settings.TELEGRAM_PUBLIC_BOT_URL}) or visit our [website]({django_settings.SITE_URL}). Thank you!")
        elif days_remaining == 2:
            # Notify user that their subscription expires in 2 days
            await send_message(user_id, f"⏳**Subscription Expires in 2 Days!**⏳\n\nYour subscription will end in 2 days. To continue accessing our content, please make sure to resubscribe before the expiration date.\n\nYou can resubscribe via our [bot]({django_settings.TELEGRAM_PUBLIC_BOT_URL}) or check out our [website]({django_settings.SITE_URL}). Thanks for being with us!")
        elif days_remaining == 3:
            # Notify user that their subscription expires in 3 days
            await send_message(user_id, f"⏳**Subscription Expires in 3 Days!**⏳\n\nJust a friendly reminder that your subscription expires in 3 days. To prevent being removed from the channel, please resubscribe soon.\n\nResubscribe through our [bot]({django_settings.TELEGRAM_PUBLIC_BOT_URL}) or visit our [website]({django_settings.SITE_URL}). We appreciate your engagement!")
        elif days_remaining == 10:
            # Notify user that their subscription expires in 10 days
            await send_message(user_id, f"⏳**Subscription Expires in 10 Days!**⏳\n\nYou have 10 days left before your subscription ends. To continue enjoying our content without interruption, please consider resubscribing before the expiration date.\n\nYou can easily resubscribe through our [bot]({django_settings.TELEGRAM_PUBLIC_BOT_URL}) or visit our [website]({django_settings.SITE_URL}). We value your membership!")
        
        # Add user back to the group if they are not in it and their subscription is still valid
        if days_remaining > 0 and user_id not in all_participants:
            try:
                await user_client(InviteToChannelRequest(channel_entity, [user_id]))
                invite_link = channel_invite_link
                await send_message(user_id, f"🎉 **Welcome To Forex.BB vip channel!**\n\n You've been successfully added to the vip channel. 👋\n\nTo join the channel again, simply click the link below:\n\n {invite_link}")
            except Exception as e:
                print(f"Failed to send invite link to user {user_id}: {e}")
                await send_message(user_id, f"test message")  

async def main():
    await user_login()
    
    # Schedule the check to run every day
    while True:
        channels = await get_channels()
        for channel in channels:
            # Attempt to get the channel entity by the ID
            try:
                channel_entity = await user_client.get_entity(PeerChannel(int(channel.telegram_channel_username)))
                channel_invite_link = channel.telegram_channel_invite_link 
                subscription_data = await get_subscription_data(channel)
                await check_subscriptions(subscription_data, channel_entity, channel_invite_link)
                print("Checked subscriptions")
            except ValueError:
                print(f"Could not find the channel entity for ID {int(channel.telegram_channel_username)}. Ensure the bot is a member of the private channel.")
        await asyncio.sleep(1)  # Sleep for 24 hours

# Start the client and the event loop
with user_client:
    user_client.loop.run_until_complete(main())
