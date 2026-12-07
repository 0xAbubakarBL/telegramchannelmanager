import asyncio
from datetime import datetime, timedelta
import json
from urllib import request
from django.http import HttpResponseRedirect, HttpResponse
from prettytable import PrettyTable
def calculate_pips(entry_price, exit_price):
    if entry_price > exit_price:
        return (entry_price - exit_price) * 10
    else:
        return (exit_price - entry_price) * 10

def add_user_to_channel(channel_id, channel_name, user_username):
    try:
        loop = asyncio.get_event_loop()
        from .mt5_and_telegram import add_user_to_channel
        try:
            # Schedule the coroutine in the Telethon client event loop
            invite_link = loop.run_until_complete(add_user_to_channel(int(channel_id), channel_name, user_username))
        except RuntimeError as e:
            response_message = f"Failed to add user to channel: {e}"
            return response_message, invite_link
    except RuntimeError as e:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        from .mt5_and_telegram import add_user_to_channel
        invite_link=""
        try:
            # Schedule the coroutine in the Telethon client event loop
            invite_link = loop.run_until_complete(add_user_to_channel(int(channel_id), channel_name, user_username))
        except RuntimeError as e:
            response_message = f"Failed to add user to channel: {e}"
            return response_message, invite_link

def send_channel_message(channel, message):
    from .mt5_and_telegram import send_message_to_channel
    try:
        loop = asyncio.get_event_loop()
        try:
            # Schedule the coroutine in the Telethon client event loop
            message = loop.run_until_complete(send_message_to_channel(channel, message))
        except RuntimeError as e:
            response_message = f"Failed to send message to channel: {e}"
            return response_message
    except RuntimeError as e:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            # Schedule the coroutine in the Telethon client event loop
            message = loop.run_until_complete(send_message_to_channel(channel, message))
        except RuntimeError as e:
            response_message = f"Failed to send message to channel: {e}"
            return response_message
        
def check_mt5_connection(server,login, password):
    try:
        loop = asyncio.get_event_loop()
        from .mt5_and_telegram import check_mt5_account
        if not server or not login or not password:
            return HttpResponse("Missing server, login, or password", status=400)
        try:
            result, message = check_mt5_account(server, login, password)
            if result:
                response_message = message
                return result, response_message
            else:
                response_message = f"Failed to verify MT5 account: {message}"
                result=False
                return result, response_message
        except Exception as e:
            response_message = f"Failed to verify MT5 account: {e}"
            result = False
            return result, response_message
    except RuntimeError as e:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        from .mt5_and_telegram import check_mt5_account
        if not server or not login or not password:
            return HttpResponse("Missing server, login, or password", status=400)
        try:
            result, message = check_mt5_account(server, login, password)
            if result:
                response_message = message
                return result, response_message
            else:
                response_message = f"Failed to verify MT5 account: {message}"
                result=False
                return result, response_message
        except Exception as e:
            response_message = f"Failed to verify MT5 account: {e}"
            result = False
            return result, response_message
        
def check_telegram_channel(channel_username):
    try:
        loop = asyncio.get_event_loop()
        from .mt5_and_telegram import check_channel
        try:
            # Schedule the coroutine in the Telethon client event loop
            result, message = loop.run_until_complete(check_channel(channel_username))
            if result:
                response_message = message
                return result, response_message
            else:
                result = False
                response_message = f"Failed to verify channel: {message}"
                return result, response_message
        except RuntimeError as e:
            result = False
            response_message = f"Failed to verify channel: {e}"
            return result, response_message
    except RuntimeError as e:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        from .mt5_and_telegram import check_channel
        try:
            # Schedule the coroutine in the Telethon client event loop
            result, message = loop.run_until_complete(check_channel(channel_username))
            if result:
                response_message = message
                return result, response_message
            else:
                result = False
                response_message = f"Failed to verify channel: {message}"
                return result, response_message
        except RuntimeError as e:
            result = False
            response_message = f"Failed to verify channel: {e}"
            return result, response_message

def get_date_range(date_type, current_datetime):
    if date_type == "DAILY":
        start = current_datetime.replace(hour=0, minute=0, second=0, microsecond=0)
        end = current_datetime.replace(hour=23, minute=59, second=59, microsecond=999999)
    elif date_type == "WEEKLY":
        day_of_week = current_datetime.weekday()
        start = current_datetime - timedelta(days=day_of_week)
        start = start.replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=6)
        end = end.replace(hour=23, minute=59, second=59, microsecond=999999)
    elif date_type == "MONTHLY":
        start = current_datetime.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        next_month = (current_datetime.replace(day=28) + timedelta(days=4)).replace(day=1)
        end = next_month - timedelta(seconds=1)
        end = end.replace(hour=23, minute=59, second=59, microsecond=999999)
    else:
        raise ValueError(f"Unsupported date type: {date_type}")
    return start, end

def get_mt5_report(from_date, to_date, server, login, password):
    from dashboard.mt5_and_telegram import get_history_orders
    positions = get_history_orders(from_date, to_date, login, password, server)
    # Create a PrettyTable object
    table = PrettyTable(border=False)

    # Define table headers            
    table.header = False
    ## Add rows to the table
    if positions:
        total_pips = 0
        red_pips = 0
        for trade in positions:
            entry_price = trade.price_open
            exit_price = trade.price_current
            pips = round(calculate_pips(entry_price, exit_price), 2)
            risk_reward = 0
            if trade.tp > 0 and trade.sl > 0:
                risk_reward = round(trade.tp/trade.sl, 2)
            if pips < 0:
                table.add_row(["❌{}".format(trade.symbol), "-{}({}RR)".format(pips, risk_reward)])
                red_pips = red_pips + pips
            elif pips > 0:
                table.add_row(["✅{}".format(trade.symbol), "+{}({}RR)".format(pips, risk_reward)])
                total_pips += pips
            else:
                table.add_row(["✅{}".format(trade.symbol), "+{}({}RR)".format(pips, risk_reward)])
                total_pips += pips
        generated_text = table.get_html_string()
        net_pips = round(total_pips - total_pips, 2)
        return generated_text, round(total_pips, 2), round(red_pips, 2), net_pips
    else:
        generated_text="No history for this week"
        return generated_text, 0, 0, 0
    
def publish_to_channel(table_data, first_table_data, last_table_data, report_text, last_report_text, channel):
    table = PrettyTable()
    table.border = False
    table.header = False
    table.align = "l"
    for row in table_data:
        table.add_row([row['column1'].replace(" ", ""), row['column2']])
        pretty_table = f'\n{table.get_string()}\n'
    
    first_table = PrettyTable()
    first_table.border = False
    first_table.header = False
    first_table.align = "l"
    for row in first_table_data:
        first_table.add_row([row['column1'].replace(" ", ""), row['column2']])
        first_pretty_table = f'\n{first_table.get_string()}\n'
    
    last_table = PrettyTable()
    last_table.border = False
    last_table.header = False
    last_table.align = "l"
    for row in last_table_data:
        last_table.add_row([row['column1'].replace(" ", ""), row['column2']])
        last_pretty_table = f'\n{last_table.get_string()}\n'
    seperator = "______________________________"
    text = report_text + first_pretty_table + pretty_table + last_pretty_table + last_report_text

    send_channel_message(channel, text)