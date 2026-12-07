from telethon import TelegramClient, errors
from telethon.tl.functions.messages import ExportChatInviteRequest, SendMessageRequest
import MetaTrader5 as mt5
import logging

from django.conf import settings

api_id = int(settings.TELEGRAM_API_ID) if settings.TELEGRAM_API_ID else 0
api_hash = settings.TELEGRAM_API_HASH
bot_token = settings.TELEGRAM_BOT_TOKEN
phone_number = settings.TELEGRAM_PHONE_NUMBER

# Replace with the target group/channel username or ID and the user's username or ID
group_username = -1002002625874
user_username = 'AbubakarLawan112'

bot_client = None
user_client = None

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def ensure_bot_connected():
    global bot_client
    if not settings.TELEGRAM_API_ID or not settings.TELEGRAM_API_HASH or not settings.TELEGRAM_BOT_TOKEN:
        raise ValueError("Set TELEGRAM_API_ID, TELEGRAM_API_HASH, and TELEGRAM_BOT_TOKEN to use Telegram bot features.")
    if bot_client is None:
        bot_client = TelegramClient('bot_session', api_id, api_hash)
    if not bot_client.is_connected():
        await bot_client.start(bot_token=settings.TELEGRAM_BOT_TOKEN)


async def ensure_user_connected():
    global user_client
    if not settings.TELEGRAM_API_ID or not settings.TELEGRAM_API_HASH or not settings.TELEGRAM_PHONE_NUMBER:
        raise ValueError("Set TELEGRAM_API_ID, TELEGRAM_API_HASH, and TELEGRAM_PHONE_NUMBER to use Telegram user features.")
    if user_client is None:
        user_client = TelegramClient('user_session', api_id, api_hash)
    await user_client.start(phone_number)


def initialize_mt5(login, password, server):
    if not mt5.initialize(login=login, password=password, server=server):
        logger.error(f"initialize() failed, error code = {mt5.last_error()}")
        return False, f"Initialization failed, error code = {mt5.last_error()}"
    return True, "MetaTrader 5 initialized successfully"

def check_mt5_account(server, login, password):
    initialized, init_message = initialize_mt5(login, password, server)
    if not initialized:
        return False, init_message

    # Attempt to log in to the account
    authorized = mt5.login(login, password=password, server=server)
    if authorized:
        logger.info(f"Connected to account #{login} on {server}")
        mt5.shutdown()
        return True, f"Connected to account #{login} on {server}"
    else:
        logger.error(f"Failed to connect to account #{login} on {server}, error code = {mt5.last_error()}")
        mt5.shutdown()
        return False, f"Failed to connect to account #{login} on {server}, error code = {mt5.last_error()}"

def get_history_orders(start, end, login, password, server):
    mt5_connection = mt5.initialize(login=login, password=password, server=server)
    if mt5_connection == True:
        return mt5.history_orders_get(start, end)


async def send_message_to_channel(channel, message):
    await ensure_bot_connected()
    await bot_client(SendMessageRequest(peer=int(channel), message=message))
    print(f'Successfully sent message to {channel} using bot')

async def check_channel(channel_identifier):
    try:
        await ensure_bot_connected()
        if not bot_client.is_connected():
            await bot_client.connect()
        entity = await bot_client.get_entity(int(channel_identifier))
        return True, f"Channel {entity.title} exists and is accessible."
    except errors.UsernameNotOccupiedError:
        return False, "The provided channel username does not exist."
    except errors.ChannelInvalidError:
        return False, "The provided channel ID is invalid."
    except Exception as e:
        return False, f"An error occurred: {e}"
    
async def send_message(peer, message):
    await ensure_bot_connected()
    await ensure_user_connected()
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

async def add_user_to_channel(channel_id, channel_name, user_username):
    await ensure_bot_connected()
    await ensure_user_connected()
    try:
        # Generate an invitation link for the group/channel using the bot client
        invite = await bot_client(ExportChatInviteRequest(peer=channel_id))
        invite_link = invite.link
        print(f'Generated invite link: {invite_link}')

        # Send the invitation link to the user
        await send_message(user_username, f"🎉 Welcome To {channel_name} vip channel!\n\n You've been successfully added to the vip channel. 👋\n\nTo join the channel again, simply click the link below:\n\n {invite_link}")
        return invite_link
    except Exception as e:
        print(f'An unexpected error occurred: {e}')
        pass
