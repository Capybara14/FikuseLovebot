import asyncio
import html

from aiogram import F, types, Router, Bot
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State

from database.sticker import process_and_upload_sticker
from keyboards.pm_mode_keyboards import final_step_keyboard, back_cmd_menu_keyboard, \
    cancel_cmd_create_keyboard
from utils.text import clean_md, format_emoji_html, format_title_html

create_command_router = Router()


class CreateCmd(StatesGroup):
    title = State()
    emoji = State()
    thumb_url = State()
    response = State()
    deny = State()


@create_command_router.message(CreateCmd.title, F.text)
async def enter_the_name(message: types.Message, state: FSMContext):
    await state.update_data(title=clean_md(message.text).capitalize().strip())
    await message.answer(
        text="*Введите эмодзи для команды*\n\n(_Можно отправить обычное или премиум-эмодзи — будет располагаться рядом с названием_)",
        parse_mode="Markdown", reply_markup=cancel_cmd_create_keyboard()
    )
    await state.set_state(CreateCmd.emoji)


@create_command_router.message(CreateCmd.emoji, F.text)
async def enter_the_emoji(message: types.Message, state: FSMContext):
    custom_emoji = next(
        (e for e in (message.entities or ()) if e.type == "custom_emoji" and e.custom_emoji_id),
        None,
    )
    if custom_emoji:
        emoji = clean_md(custom_emoji.extract_from(message.text))
        custom_emoji_id = custom_emoji.custom_emoji_id
    else:
        emoji = clean_md(message.text)
        custom_emoji_id = None
    await state.update_data(
        title=emoji + " " + await state.get_value("title"),
        custom_emoji_id=custom_emoji_id,
    )
    await message.answer(text="*Отправьте стикер для иконки команды*\n\n(_Напишите /skip для пропуска_)",
                        parse_mode="Markdown", reply_markup=cancel_cmd_create_keyboard())
    await state.set_state(CreateCmd.thumb_url)


@create_command_router.message(CreateCmd.thumb_url, Command("skip"))
async def skip_sticker(message: types.Message, state: FSMContext):
    await state.update_data(thumb_url=None)
    await message.answer(
        text="*Введите текст совершённого действия*\n\n\\[Твой ник]  *ТВОЙ ТЕКСТ*  \\[Ник того, кто принял]\n\n(_Пример: _`поцеловал(а)`)",
        parse_mode="Markdown", reply_markup=cancel_cmd_create_keyboard())
    await state.set_state(CreateCmd.response)


@create_command_router.message(CreateCmd.thumb_url, F.sticker)
async def enter_the_sticker(message: types.Message, bot: Bot, state: FSMContext):
    thumb_url = None
    sticker = message.sticker

    if sticker.is_animated or sticker.is_video:
        file_id = sticker.thumbnail.file_id if sticker.thumbnail else None
    else:
        file_id = sticker.file_id

    if file_id:
        try:
            file_info = await bot.get_file(file_id)
            raw = await bot.download_file(file_info.file_path)
            thumb_url = await asyncio.to_thread(process_and_upload_sticker, raw)
        except Exception as e:
            print(e)

    await state.update_data(thumb_url=thumb_url)
    await message.answer(
        text="*Введите текст совершённого действия*\n\n\\[Твой ник]  *ТВОЙ ТЕКСТ*  \\[Ник того, кто принял]\n\n(_Пример: _`поцеловал(а)`)",
        parse_mode="Markdown", reply_markup=cancel_cmd_create_keyboard()
    )
    await state.set_state(CreateCmd.response)


@create_command_router.message(CreateCmd.response, F.text)
async def enter_text_response(message, state):
    await state.update_data(response=clean_md(message.text).lower())
    await message.answer(
        "*Введите текст отказа от действия*\n\n\\[Ник того, кто отказался]  *ТВОЙ ТЕКСТ*\n\n(_Пример: _`не хочет целоваться`)",
        parse_mode="Markdown", reply_markup=cancel_cmd_create_keyboard()
    )
    await state.set_state(CreateCmd.deny)


@create_command_router.message(CreateCmd.deny, F.text)
async def final_check(message, state, storage):
    await state.update_data(deny=clean_md(message.text).lower())

    user_id = str(message.from_user.id)
    data = await state.get_data()
    new_command = {
        "title": data["title"],
        "custom_emoji_id": data["custom_emoji_id"],
        "thumb_url": data["thumb_url"],
        "text_response": data["response"],
        "text_deny": data["deny"],
        "uses_count": "0"
    }

    if user_id not in storage.commands_cache or storage.commands_cache[user_id] == []:
        storage.commands_cache[user_id] = []
        commands_max_num = 0
    else:
        commands_max_num = max([int(i["id"].split("_")[1]) for i in storage.commands_cache[user_id]]) + 1
    storage.commands_cache[user_id].append(new_command | {"id": f"{user_id}_{commands_max_num}"})

    premium_emoji = format_emoji_html(new_command) if new_command.get("custom_emoji_id") else "отсутствует"
    await message.answer(
        text=f"<b>Проверьте правильность ввода:</b>\n\n"
             f"   • <i>Название:</i> {format_title_html(new_command)}\n"
             f"   • <i>Согласие:</i> {html.escape(new_command['text_response'])}\n"
             f"   • <i>Отказ:</i> {html.escape(new_command['text_deny'])}\n"
             f"   • <i>Стикер-превью:</i> {'есть' if new_command.get('thumb_url') else 'отсутствует'}\n"
             f"   • <i>Премиум эмодзи:</i> {premium_emoji}",
        reply_markup=final_step_keyboard(f"{user_id}_{commands_max_num}"),
        parse_mode="HTML"
    )
    await state.clear()


# Завершение
async def successfully_create(call, bot):
    await bot.edit_message_text(
        text="*Команда успешно сохранена!*",
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        reply_markup=back_cmd_menu_keyboard(),
        parse_mode="Markdown"
    )
