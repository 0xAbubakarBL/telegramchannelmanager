import time
import os
import django
import requests
import asyncio
import telegram
import MetaTrader5 as mt5
import tracemalloc
from datetime import datetime
from bs4 import BeautifulSoup
from io import BytesIO
from PIL import Image
from asgiref.sync import sync_to_async

# Set up the Django environment
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "main.settings")
django.setup()

from users.models import Trades, Settings, Channels
from django.core.exceptions import ObjectDoesNotExist

# Initialize the MT5 API and connect to your account
username = int("80826864") # Username must be an int
password = str("-xLf2hHu") # Password must be a string
trading_server = str("MetaQuotes-Demo") # Server must be a string

@sync_to_async
def get_settings():
    return Settings.objects.get_or_create_settings()

@sync_to_async
def get_channels():
    return list(Channels.objects.filter(education=False))

@sync_to_async
def get_trades():
    return list(Trades.objects.all())

@sync_to_async
def get_pending_trades():
    return list(Trades.objects.filter(pending=True))

@sync_to_async
def get_open_trades():
    return list(Trades.objects.filter(closed=False))

@sync_to_async
def get_trade_message_id(trade_ticket):
    try:    
        trade = Trades.objects.filter(trade_ticket=trade_ticket).first()
        return trade.message_id
    except ObjectDoesNotExist:
        print("Object does not exist.")
        return None
    
@sync_to_async
def get_trade_message_id_tradeid(trade_id):
    try:    
        trade = Trades.objects.filter(trade_id=trade_id).first()
        return trade.message_id
    except ObjectDoesNotExist:
        print("Object does not exist.")
        return None

@sync_to_async
def save_trade(message_id, trade_id, ticket, pending, sl, tp, entry):
    new_trade = Trades(message_id=message_id, trade_id=trade_id, trade_ticket= ticket, pending= pending, sl=sl, tp=tp, entry=entry)
    new_trade.save()

@sync_to_async
def get_trade_by_ticket(trade_ticket):
    try:
        trade = Trades.objects.filter(trade_ticket=trade_ticket).first()
        return trade
    except ObjectDoesNotExist:
        print("Object does not exist.")
        return None

@sync_to_async
def change_sl(trade_ticket, sl):
    trade = Trades.objects.filter(trade_ticket=trade_ticket).first()
    trade.sl = sl
    trade.save()

@sync_to_async
def change_tp(trade_ticket, tp):
    trade = Trades.objects.filter(trade_ticket=trade_ticket).first()
    trade.tp = tp
    trade.save()

@sync_to_async
def change_entry(trade_ticket, entry):
    trade = Trades.objects.filter(trade_ticket=trade_ticket).first()
    trade.entry = entry
    trade.save()

@sync_to_async
def change_close(closed, trade_ticket):
    trade = Trades.objects.filter(trade_ticket=trade_ticket).first()
    trade.closed = closed
    trade.save()

@sync_to_async
def change_close_tradeid(closed, trade_id):
    trade = Trades.objects.filter(trade_id=trade_id).first()
    trade.closed = closed
    trade.save()

@sync_to_async
def change_pending(trade_id, ticket, pending):
    trade = Trades.objects.filter(trade_ticket=ticket).first()
    trade.pending = pending
    trade.trade_id = trade_id
    trade.save()

async def process_image_link(image_url):
    target_class = "tv-snapshot-image"
    # URL of the page containing the image
    unprocessed_url = image_url
    url = "https://www.tradingview.com/{}".format(unprocessed_url.replace(" ", ""))
    # Send an HTTP GET request to the URL
    response = requests.get(url)
    
    if response.status_code == 200:
        # Parse the HTML content of the page
        soup = BeautifulSoup(response.text, 'html.parser')

        # Find the image tag with the specified class
        img_tag = soup.find('img', class_=target_class)

        if img_tag and 'src' in img_tag.attrs:
            image_url = img_tag['src']

            # Download the image from the extracted URL
            image_response = requests.get(image_url)

            if image_response.status_code == 200:
                image_bytes = BytesIO(image_response.content)
                image = Image.open(image_bytes)
                image_bytes.seek(0)
                # Send the image to the channel with the specified caption
                return image_bytes
            else:
                print("Failed to download the image.")
                return False
        else:
            print(f"Image with class '{target_class}' not found on the page.")
            return False
    else:
        print("Failed to retrieve the page content.")
        return False
    
async def send_telegram_message(message, image_url, channel_username):
    settings = await get_settings()
    BOT_TOKEN = settings.telegram_bot_token
    TOKEN = BOT_TOKEN
    bot = telegram.Bot(token=TOKEN)
    if image_url == None:
        sent_message = await bot.send_message(chat_id=channel_username, text=message)
        return sent_message.id
    else:
        image = await process_image_link(image_url)
        if image != False:
            sent_message = await bot.send_photo(chat_id=channel_username, photo=image, caption=message)
            return sent_message.id
        else:
            sent_message = await bot.send_message(chat_id=channel_username, text=message)
            return sent_message.id

async def send_close_telegram_message(message_id, text, channel_username):
    settings = await get_settings()
    BOT_TOKEN = settings.telegram_bot_token
    TOKEN = BOT_TOKEN
    bot = telegram.Bot(token=TOKEN)
    await bot.send_message(chat_id=channel_username, text=text, reply_to_message_id=message_id)

async def check_new_trades(all_open_trades, all_pending_orders):
    trades = await get_trades()
    database_pending = await get_pending_trades()
    
    all_trades = []
    for trade in trades:
        all_trades.append(trade.trade_ticket)

    all_trades_pending = []
    for trade in trades:
        all_trades_pending.append(trade.trade_ticket)

    all_database_pending = []
    for trade in database_pending:
        all_database_pending.append(trade.trade_ticket)    

    # Get new and non existing users
    open_trades = [item for item in all_open_trades if str(item.ticket) not in str(all_trades)]
    pending_orders = [item for item in all_pending_orders if str(item.ticket) not in str(all_trades_pending)]
    triggered_trades = [item for item in all_open_trades if str(item.ticket) in str(all_database_pending)]
    
    return open_trades, pending_orders, triggered_trades

async def check_new_closed_trades(open_trades, history, history_deal):
    
    all_pending_trades = [item for item in history if item.state == 2]
    all_closed_trades = [item for item in history_deal if item.entry == 1]
    
    all_trades = []
    all_trades_position_id = []

    if open_trades:
        for trade in open_trades:
            all_trades.append(trade.trade_ticket)

        for trade in open_trades:
            all_trades_position_id.append(trade.trade_id)

    closed_pending_trades = [item for item in all_pending_trades if str(item.ticket) in str(all_trades)]
    closed_trades = [item for item in all_closed_trades if str(item.position_id) in str(all_trades_position_id)]

    return closed_trades, closed_pending_trades

async def check_changes(all_open_trades, all_pending_orders):
    changed_sl = []
    changed_tp = []
    changed_entry = []
    for trade in all_open_trades:
        database_trade = await get_trade_by_ticket(trade.ticket)
        if database_trade != None:
            if trade.sl != database_trade.sl:
                changed_sl = trade

            if trade.tp != database_trade.tp:
                changed_tp = trade
            
            if trade.price_open != database_trade.entry and database_trade.pending == True:
                changed_entry = trade
            
    for trade in all_pending_orders:
        database_trade = await get_trade_by_ticket(trade.ticket)
        if database_trade != None:
            if trade.sl != database_trade.sl:
                changed_sl = trade

            if trade.tp != database_trade.tp:
                changed_tp = trade
            
            if trade.price_open != database_trade.entry and database_trade.pending == True:
                changed_entry = trade
    return [changed_sl], [changed_tp], [changed_entry]

# Define a function to copy new trades to Telegram
async def copy_new_trade_to_telegram(trade, channel_username):
    order_type = ""
    price = ""
    order_time = ""
    if trade.type == 0:
        order_type = "BUY"
        order_time = " NOW"
        price = str(trade.price_open)
    elif trade.type == 1:
        order_type = "SELL"
        order_time = " NOW"
        price = str(trade.price_open)
    elif trade.type == 2:
        order_type = "BUY LIMIT"
        order_time = ""
        price = str(trade.price_open)
    elif trade.type == 3:
        order_type = "SELL LIMIT"
        order_time = ""
        price = str(trade.price_open)

    # Split the text based on commas and remove white spaces
    elements = [element.strip() for element in trade.comment.split(',')]
    elements = [element for element in elements if element]

    url = None
    tps = []

    # Check and assign values accordingly
    for element in elements:
        try:
            element_as_int = float(element)
            tps.append(element_as_int)
        except ValueError:
            url = element

    tps.append(float(trade.tp))
    take_profit = ""
    if len(tps) < 2:
        for count, tp in enumerate(tps):
            take_profit += "TP : {}\n".format(tp)
    else:
        for count, tp in enumerate(tps):
            take_profit += "TP {}: {}\n".format(count + 1,tp)
    # Extract trade information (e.g., symbol, volume, type)
    trade_info = f"{order_type} {trade.symbol}{order_time} @ {price}\n\n{take_profit} \nSL : {trade.sl}"
    
    return await send_telegram_message(trade_info, url, channel_username)

async def main():
    # Continuously monitor for new trades
    while True:
        channels = await get_channels()
        for channel in channels:
            mt5_connection = mt5.initialize(login=channel.mt5_login, password=channel.mt5_password, server=channel.mt5_server_name)
            if mt5_connection:
                print("check")
                channel_username = channel.telegram_channel_username
                from_date=datetime(2023,1,1)
                to_date=datetime(2525,1,1)
                trades = await get_trades()
                get_open = await get_open_trades()
                history = mt5.history_orders_get(from_date, to_date)
                history_deals = mt5.history_deals_get(from_date, to_date)

                # Retrieve the list of open trades from MT5
                all_open_trades = mt5.positions_get()
                all_pending_orders = mt5.orders_get()
                
                open_trades, pending_orders, triggered_trades = await check_new_trades(all_open_trades, all_pending_orders)
                closed_trades, closed_pending_trades = await check_new_closed_trades(get_open, history, history_deals)
                
                if open_trades is not None:
                    for trade in open_trades:
                        message_id = await copy_new_trade_to_telegram(trade, channel_username)
                        await save_trade(message_id, trade.identifier, trade.ticket, False, trade.sl, trade.tp, trade.price_open)
                
                if pending_orders is not None:
                    for trade in pending_orders:
                        message_id = await copy_new_trade_to_telegram(trade, channel_username)
                        await save_trade(message_id, "", trade.ticket, True, trade.sl, trade.tp, trade.price_open)

                if triggered_trades is not None:
                    for trade in triggered_trades:
                        await change_pending(trade.identifier, trade.ticket, False)
                        message_id = await get_trade_message_id(trade.identifier)
                        text = "Trade Triggered"
                        await send_close_telegram_message(message_id, text, channel_username)

                
                changed_sl, changed_tp, changed_entry = await check_changes(all_open_trades, all_pending_orders)
                def is_nested_list_not_empty(nested_list):
                    for sublist in nested_list:
                        if sublist:
                            return True
                    return False
                
                if is_nested_list_not_empty(changed_sl):
                    for trade in changed_sl:
                        await change_sl(trade.ticket, trade.sl)
                        message_id = await get_trade_message_id(trade.ticket)
                        text = "Move Stop Loss to {}".format(trade.sl)
                        await send_close_telegram_message(message_id, text, channel_username)

                if is_nested_list_not_empty(changed_tp):
                    for trade in changed_tp:
                        await change_tp(trade.ticket, trade.tp)
                        message_id = await get_trade_message_id(trade.ticket)
                        text = "Move Take Profit to {}".format(trade.tp)
                        await send_close_telegram_message(message_id, text, channel_username)
                
                if is_nested_list_not_empty(changed_entry):
                    for trade in changed_entry:
                        await change_entry(trade.ticket, trade.price_open)
                        message_id = await get_trade_message_id(trade.ticket)
                        text = "Change Entry to {}".format(trade.price_open)
                        await send_close_telegram_message(message_id, text, channel_username)

                if closed_trades:
                    for trade in closed_trades:
                        message_id = await get_trade_message_id_tradeid(trade.position_id)
                        if message_id:
                            await change_close_tradeid(True, trade.position_id)
                            if trade.reason == 5:
                                text = "Take Profit Hit"
                                await send_close_telegram_message(message_id, text, channel_username)
                            elif trade.reason == 4:
                                text = "Stop Loss Hit"
                                await send_close_telegram_message(message_id, text, channel_username)
                            elif trade.reason == 0 or trade.reason == 1 or trade.reason == 2:
                                text = "Close Trade Now!!!"
                                await send_close_telegram_message(message_id, text, channel_username)      

                if closed_pending_trades:
                    for trade in closed_pending_trades:
                        message_id = await get_trade_message_id(trade.ticket)
                        if message_id:
                            await change_close(True, trade.ticket)
                            if trade.type == 3:
                                text = "Cancel Sell Limit"
                                await send_close_telegram_message(message_id, text, channel_username)
                            elif trade.type == 2:
                                text = "Cancel Buy Limit"
                                await send_close_telegram_message(message_id, text, channel_username)

                # Sleep for a while to avoid excessive API requests (adjust as needed)
                time.sleep(1)  # Sleep for 5 seconds before checking for new trades again
            else:
                print("MT5 login failed. Please check your credentials.")
                exit()

if __name__ == "__main__":
    # Start tracking memory allocations
    tracemalloc.start()

    loop = asyncio.new_event_loop()
    
    loop.run_until_complete(main())

    # Print memory allocation traceback
    current, peak = tracemalloc.get_traced_memory()
    print(f"Current memory usage is {current / 10**6}MB; Peak was {peak / 10**6}MB.")

    # Stop tracing memory allocations
    tracemalloc.stop()