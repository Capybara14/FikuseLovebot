import os
from dotenv import load_dotenv

load_dotenv()

EMOJI_TEMPLATE = "https://cdn.jsdelivr.net/npm/emoji-datasource-apple@15.0.1/img/apple/64/{code}.png"
BOT_TOKEN = os.getenv("BOT_TOKEN")
BOT_USERNAME = os.getenv("BOT_USERNAME")
OWNER_ID = os.getenv("OWNER_ID")
IMAGEKIT_PRIVATE_KEY = os.getenv("IMAGEKIT_PRIVATE_KEY")
ADMINS = os.getenv("ADMINS").split(" ")
FILE_COMMANDS_PATH = "database/commands.json"
FILE_USERS_PATH = "database/users.json"
FILE_CHATS_PATH = "database/chats.json"
TIMEOUT = 900
SERVICE_MESSAGES_TIMEOUT = 90
LIMIT_OF_COMMANDS = 50
COMMANDS_PER_PAGE = 10