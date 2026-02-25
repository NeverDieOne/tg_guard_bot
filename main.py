from dataclasses import dataclass
from enum import StrEnum, auto

from environs import Env
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    ApplicationBuilder,
    CallbackQueryHandler,
    ChatJoinRequestHandler,
    ContextTypes,
)


class CallbackType(StrEnum):
    JOIN_REQUEST = auto()


@dataclass
class CallbackData:
    type: CallbackType
    payload: object


async def join_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.chat_join_request:
        return

    await context.bot.send_message(
        chat_id=update.chat_join_request.from_user.id,
        text='Ты человек?',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton('Да', callback_data=CallbackData(
                type=CallbackType.JOIN_REQUEST,
                payload={
                    'approve': 1,
                    'chat_id': int(update.chat_join_request.chat.id),
                    'user_id': int(update.chat_join_request.from_user.id)
                }
            ))],
            [InlineKeyboardButton('Нет', callback_data=CallbackData(
                type=CallbackType.JOIN_REQUEST,
                payload={
                    'approve': 0
                }
            ))]
        ])
    )


async def approve_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.callback_query:
        return
    
    await update.callback_query.answer()
    
    if not update.callback_query.data:
        return

    callback_data: CallbackData = update.callback_query.data  # ty: ignore[invalid-assignment]
    payload: dict[str, int] = callback_data.payload  # ty: ignore[invalid-assignment]

    if payload['approve']:
        await context.bot.approve_chat_join_request(
            chat_id=payload['chat_id'],
            user_id=payload['user_id']
        )
    else:
        await context.bot.decline_chat_join_request(
            chat_id=payload['chat_id'],
            user_id=payload['user_id']
        )


def _is_join_request(obj: object) -> bool:
    if not isinstance(obj, CallbackData):
        return False
    if obj.type != CallbackType.JOIN_REQUEST:
        return False
    return True


if __name__ == '__main__':
    env = Env()
    env.read_env()

    app = ApplicationBuilder() \
        .token(env.str("TG_BOT_TOKEN")) \
        .arbitrary_callback_data(True) \
        .build()

    app.add_handler(ChatJoinRequestHandler(join_callback))
    app.add_handler(CallbackQueryHandler(approve_callback, pattern=_is_join_request))
    app.run_polling()
