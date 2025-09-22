import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- SECRETS ---
BOT_TOKEN = os.getenv('BOT_TOKEN')
AUTHID = os.getenv('AUTHID')
# Load chat IDs and split them into a list
CHAT_IDS = os.getenv('CHAT_IDS', '').split(',')

# --- FILE PATHS ---
POSTED_ITEMS_FILE = 'posted_items.json'
BASE_DATA_FILE = 'base.json'
LOG_FILE = 'parser.log'
STATUS_LOG_FILE = 'parser_status.log'

# --- API & URLS ---
BASE_URL = 'https://skinbaron.de/api/v2/Browsing/FilterOffers?appId=730&sort=NF&language=en'
STICKER_URL = f'{BASE_URL}&sticker=True'
NEW_ITEMS_URL = BASE_URL
ADD_TO_BASKET_URL = "https://skinbaron.de/api/v2/ShoppingCart/Add"

# --- TIMING ---
API_COOLDOWN_SECONDS = 1
CYCLE_COOLDOWN_SECONDS = 2.5
MONITOR_RESTART_DELAY_SECONDS = 60

# --- HEADERS & COOKIES ---
COOKIES = {
    'OptanonAlertBoxClosed': '2024-10-25T06:14:12.448Z',
    '_gcl_au': '1.1.1273166244.1729836852',
    '_ga': 'GA1.1.1421654962.1729836853',
    'OptanonConsent': 'isGpcEnabled=0&datestamp=Thu+Oct+31+2024+17%3A56%3A39+GMT%2B0000+(Greenwich+Mean+Time)&version=202402.1.0&browserGpcFlag=0&isIABGlobal=false&hosts=&landingPath=NotLandingPage&groups=C0001%3A1%2CC0002%3A1%2CC0004%3A1&geolocation=BE%3BVLG&AwaitingReconsent=false',
    'AUTHID': AUTHID,
    '_ga_2GJ9SKFW5X': "GS1.1.1730397400.14.0.1730397609.60.0.0"
}
HEADERS_FOR_ADD = {
    "host": "skinbaron.de",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/118.0",
    "accept": "application/json, text/plain, */*",
    "content-type": "application/json",
    "x-requested-with": "XMLHttpRequest",
    "referer": "https://skinbaron.de/ru/csgo?sort=NF",
    "origin": "https://skinbaron.de",
}