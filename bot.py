from database import (
    init_db,
    list_reminders,
    add_reminder,
    set_user_timezone,
    get_user_timezone,
)
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from datetime import datetime
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from zoneinfo import ZoneInfo

from config import BOT_TOKEN


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hello! Welcome to Reminder Bot. 🤖")


async def list_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    timezone_name = get_user_timezone(user_id)

    if not timezone_name:
        await update.message.reply_text(
            "Please set your timezone first.\nExample: /timezone Europe/Berlin"
        )
        return

    timezone = ZoneInfo(timezone_name)
    reminders = list_reminders(user_id)

    if not reminders:
        await update.message.reply_text("You don't have any reminders yet.")
        return

    text = "Your reminders:\n\n"

    for reminder in reminders:
        reminder_id, message, remind_at, is_sent = reminder

        utc_time = datetime.strptime(remind_at, "%Y-%m-%d %H:%M:%S").replace(
            tzinfo=ZoneInfo("UTC")
        )

        local_time = utc_time.astimezone(timezone)

        text += f"ID: {reminder_id}\n"
        text += f"Message: {message}\n"
        text += f"Time: {local_time.strftime('%Y-%m-%d %H:%M:%S')}\n\n"

    await update.message.reply_text(text)


async def add_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if len(context.args) < 3:
        await update.message.reply_text("Usage: /add YYYY-MM-DD HH:MM message")
        return
    user_id = update.effective_user.id

    timezone_name = get_user_timezone(user_id)

    if not timezone_name:
        await update.message.reply_text(
            "Please set your timezone first.\nExample: /timezone Europe/Berlin"
        )
        return
    date = context.args[0]
    time = context.args[1]
    message = " ".join(context.args[2:])

    try:
        local_time = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")

        timezone = ZoneInfo(timezone_name)

        local_time = local_time.replace(tzinfo=timezone)

        utc_time = local_time.astimezone(ZoneInfo("UTC"))
    except ValueError:
        await update.message.reply_text("Invalid date or time format!")
        return

    reminder_id = add_reminder(
        user_id=update.effective_user.id,
        chat_id=update.effective_chat.id,
        message=message,
        remind_at=utc_time.strftime("%Y-%m-%d %H:%M:%S"),
    )

    await update.message.reply_text(f"Reminder saved successfully! ID: {reminder_id}")


async def timezone_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.effective_user.id

    if not context.args:
        current_timezone = get_user_timezone(user_id)

        if current_timezone:
            await update.message.reply_text(
                f"Your current timezone is: {current_timezone}\n"
                "To change it, use:\n"
                "/timezone Asia/Tehran"
            )
        else:
            await update.message.reply_text(
                "Please set your timezone.\nExample: /timezone Asia/Tehran"
            )
        return

    timezone = context.args[0]

    try:
        ZoneInfo(timezone)

    except (ZoneInfoNotFoundError, ValueError):
        await update.message.reply_text(
            "Invalid timezone!\nExample: Europe/Berlin or Asia/Tehran"
        )
        return

    set_user_timezone(user_id, timezone)

    await update.message.reply_text(f"Timezone successfully set to: {timezone}")


def main():
    init_db()

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("list", list_command))
    app.add_handler(CommandHandler("add", add_command))
    app.add_handler(CommandHandler("timezone", timezone_command))

    print("Bot is running...")

    app.run_polling()


if __name__ == "__main__":
    main()
