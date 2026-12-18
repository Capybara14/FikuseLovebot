from aiogram.enums import ButtonStyle
from aiogram.types import InputRichBlockSectionHeading, InputRichMessage, InputRichBlockParagraph, \
    InputRichBlockButtons, rich_message_button, RichMessageButton, InputRichBlockTable, RichBlockTableCell, \
    RichTextButton, RichTextCustomEmoji

import config
from keyboards.callbacks import BtnCallback
from keyboards.pm_mode_keyboards import commands_keyboard, chat_commands_keyboard, choose_chat_keyboard, \
    add_to_chat_keyboard


async def cmd_menu(message, bot, storage, target_id=None, bot_message_id=None, page=0):
    if target_id is None:
        target_id = str(message.chat.id)
    cmds = storage.commands_cache.get(target_id) or []
    per_page = config.COMMANDS_PER_PAGE
    total_pages = max(1, (len(cmds) + per_page - 1) // per_page)
    page = max(0, min(page, total_pages - 1))
    table = []
    if not cmds:
        head = InputRichBlockSectionHeading(size=4, text="❗ У вас ещё нет команд\n")
    else:
        head = InputRichBlockSectionHeading(size=1, text="📋 Ваши RP-команды:")
        page_cmds = cmds[page * per_page:(page + 1) * per_page]
        for cmd in page_cmds:
            if cmd.get("custom_emoji_id"):
                parts = cmd["title"].split(maxsplit=1)
                custom_emoji = RichTextCustomEmoji(
                    custom_emoji_id=str(cmd["custom_emoji_id"]),
                    alternative_text=parts[0],
                )
                cell_text = [custom_emoji, f" {parts[1]}"] if len(parts) > 1 else custom_emoji
            else:
                cell_text = cmd["title"]
            table.append([
                RichBlockTableCell(text=cell_text, align="left", valign="middle"),
                RichBlockTableCell(
                    text=RichTextButton(button=RichMessageButton(text="Детали", style=ButtonStyle.PRIMARY,
                                                                 callback_data=BtnCallback(
                                                                     action="command_details",
                                                                     cmd_id=cmd["id"]).pack())),
                    align="right", valign="middle"),
            ])
        table = InputRichBlockTable(is_striped=True, cells=table)

    end = InputRichBlockButtons(buttons=[RichMessageButton(text="Создать команду", style=ButtonStyle.SUCCESS,
                                                           callback_data=BtnCallback(action="add_command").pack())])

    blocks = [head, table, end] if table else [head, end]

    if bot_message_id is not None:
        await bot.edit_message_text(
            rich_message=InputRichMessage(blocks=blocks),
            chat_id=message.chat.id,
            message_id=int(bot_message_id),
            reply_markup=commands_keyboard(user_id=target_id, storage=storage, page=page))
    else:
        await message.answer_rich(rich_message=InputRichMessage(blocks=blocks),
                             reply_markup=commands_keyboard(user_id=target_id, storage=storage, page=page))


async def chat_menu(bot_message_id, chat_id, title, storage, message, bot, page=0):
    chat_id = str(chat_id)
    cmds = storage.chats_cache.get(chat_id, {}).get("cmds", {})
    valid_cmds = []
    for cmd_trigger, cmd_id in list(cmds.items()):
        cmd = storage.find_cmd(cmd_id)
        if cmd is None:
            cmds.pop(cmd_trigger, None)
            continue
        valid_cmds.append((cmd_trigger, cmd))

    per_page = config.COMMANDS_PER_PAGE
    total_pages = max(1, (len(valid_cmds) + per_page - 1) // per_page)
    page = max(0, min(page, total_pages - 1))

    table = []
    if not valid_cmds:
        head = InputRichBlockSectionHeading(size=4, text="❗ В чате ещё нет команд, выберите действие")
    else:
        head = InputRichBlockSectionHeading(size=1, text=f"💬 Команды чата {title}:")
        page_cmds = valid_cmds[page * per_page:(page + 1) * per_page]
        for cmd_trigger, cmd in page_cmds:
            table.append([
                RichBlockTableCell(text=f"{cmd_trigger}\u200b", align="left", valign="middle"),
                RichBlockTableCell(
                    text=RichTextButton(button=RichMessageButton(text="Детали", style=ButtonStyle.PRIMARY,
                                                                 callback_data=BtnCallback(
                                                                     action="chat_cmd_details",
                                                                     chat_id=chat_id,
                                                                     cmd_id=cmd["id"]).pack())),
                    align="right", valign="middle"),
            ])
        table = InputRichBlockTable(is_striped=True, cells=table)

    end = InputRichBlockButtons(buttons=[
        RichMessageButton(
            text="Добавить команду",
            style=ButtonStyle.SUCCESS,
            switch_inline_query_current_chat=f"@add_cmd:{chat_id}:{bot_message_id}",
        )
    ])

    blocks = [head, table, end] if table else [head, end]

    await bot.edit_message_text(
        rich_message=InputRichMessage(blocks=blocks),
        chat_id=message.chat.id,
        message_id=int(bot_message_id),
        reply_markup=chat_commands_keyboard(chat_id, storage, page=page))


async def choose_chat_menu(message, bot, storage, user_id, bot_message_id=None):
    chats = (storage.users_cache.get(str(user_id)) or {}).get("chats")
    kb = await choose_chat_keyboard(chats, bot) if chats else None
    if kb and kb.inline_keyboard:
        rich_msg = InputRichMessage(
            blocks=[InputRichBlockParagraph(text="Выберите чат для настройки:")]
        )
        if bot_message_id is not None:
            await bot.edit_message_text(
                rich_message=rich_msg,
                chat_id=message.chat.id,
                message_id=int(bot_message_id),
                reply_markup=kb,
            )
        else:
            await message.answer_rich(rich_message=rich_msg, reply_markup=kb)
    else:
        rich_msg = InputRichMessage(
            blocks=[
                InputRichBlockParagraph(
                    text="❗ Вы не являетесь админом ни одного из чатов, где есть бот",
                )
            ]
        )
        if bot_message_id is not None:
            await bot.edit_message_text(
                rich_message=rich_msg,
                chat_id=message.chat.id,
                message_id=int(bot_message_id),
                reply_markup=add_to_chat_keyboard(),
            )
        else:
            await message.answer_rich(rich_message=rich_msg, reply_markup=add_to_chat_keyboard())
