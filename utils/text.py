import html


def clean_md(text: str) -> str:
    """Удаляет символы разметки Markdown."""
    for char in ("_", "*", "`", "[", "]"):
        text = text.replace(char, "")
    return text.strip()


def format_emoji_html(cmd: dict) -> str:
    emoji = html.escape(cmd["title"].split(maxsplit=1)[0])
    custom_emoji_id = cmd.get("custom_emoji_id")
    if custom_emoji_id:
        return f'<tg-emoji emoji-id="{html.escape(str(custom_emoji_id))}">{emoji}</tg-emoji>'
    return emoji


def format_title_html(cmd: dict) -> str:
    parts = cmd["title"].split(maxsplit=1)
    if len(parts) == 1:
        return format_emoji_html(cmd)
    return f"{format_emoji_html(cmd)} {html.escape(parts[1])}"

def html_link_to_user(user_id=None, user_name=None, chat: bool = False) -> str:
    if chat:
        return f'<a href="https://t.me/{user_name}">' if user_name else '<a>'
    if user_name:
        return f'<a href="https://t.me/{user_name}">'
    if user_id is not None:
        return f'<a href="tg://user?id={user_id}">'
    return '<a>'