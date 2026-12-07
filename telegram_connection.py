from telethon import TelegramClient, errors
from telethon.tl.functions.messages import ExportChatInviteRequest, SendMessageRequest
import os
import django

# Replace these with your own API ID and Hash for both bot and user
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "main.settings")
django.setup()

from django.conf import settings

api_id = int(settings.TELEGRAM_API_ID) if settings.TELEGRAM_API_ID else 0
api_hash = settings.TELEGRAM_API_HASH
bot_token = settings.TELEGRAM_BOT_TOKEN
phone_number = settings.TELEGRAM_PHONE_NUMBER

# Replace with the target group/channel username or ID and the user's username or ID
group_username = 1002225590452
user_username = 'AbubakarLawan112'

# Create the bot client
if not api_id or not api_hash or not bot_token:
    raise ValueError("Set TELEGRAM_API_ID, TELEGRAM_API_HASH, and TELEGRAM_BOT_TOKEN before using this module.")
bot_client = TelegramClient('bot_session', api_id, api_hash).start(bot_token=bot_token)

# Create the user client
user_client = TelegramClient('user_session', api_id, api_hash)
async def send_message_to_channel(message, channel):
    await bot_client(SendMessageRequest(peer=channel, message=message))
    print(f'Successfully sent message to {channel} using bot')

async def send_message(peer, message):
    await user_client.start(phone_number)   
    try:
        # Try to send the message using the bot client
        await bot_client(SendMessageRequest(peer=peer, message=message))
        print(f'Successfully sent message to {peer} using bot')
    except errors.RPCError as e:
        if 'User is blocked' in str(e):
            print('Bot cannot use this method, trying with user account...')
        elif 'USER_BOT_INVALID' in str(e):
            print('Bot cannot send messages to this user, trying with user account...')
        else:
            print(f'Failed to send message using bot: {e}')
            return

        try:
            # If bot is blocked or cannot send to user, try to send the message using the user client
            await user_client(SendMessageRequest(peer=peer, message=message))
            print(f'Successfully sent message to {peer} using user account')
        except errors.RPCError as e:
            print(f'Failed to send message using user account: {e}')

async def add_user_to_channel():
    await user_client.start(phone_number)    
    try:
        # Generate an invitation link for the group/channel using the bot client
        invite = await bot_client(ExportChatInviteRequest(peer=group_username))
        invite_link = invite.link
        print(f'Generated invite link: {invite_link}')

        # Send the invitation link to the user
        await send_message(bot_client, user_client, user_username, f"Join our group/channel: {invite_link}")
    except Exception as e:
        print(f'An unexpected error occurred: {e}')
