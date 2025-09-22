import requests
import json
import telebot
import time
import os
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional

# Import all configuration from the config.py file
import config

# --- SETUP ---
# Set up logging using the path from our config file
logging.basicConfig(filename=config.LOG_FILE, level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
# Change directory to the script's location to ensure file paths are correct
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# --- CLASSES ---

class SkinBaronAPI:
    """Handles all communication with the SkinBaron API."""
    def __init__(self, cookies: Dict, headers: Dict):
        self.cookies = cookies
        self.headers = headers

    def fetch_offers(self, url: str) -> List[Dict[str, Any]]:
        """Fetches offers from a given SkinBaron URL."""
        logging.debug(f'Fetching URL: {url}')
        try:
            response = requests.get(url, cookies=self.cookies)
            response.raise_for_status()
            logging.debug(f'Successfully fetched data from {url} at {datetime.now().strftime("%H:%M:%S")}')
            data = response.json()
            return data.get("aggregatedMetaOffers", [])
        except requests.RequestException as e:
            logging.error(f'Failed to fetch data from {url}: {e}')
            return []

    def add_to_basket(self, item: Dict[str, Any]) -> bool:
        """Adds a given item to the shopping basket."""
        data_to_add = self._get_item_identifiers(item)
        try:
            response = requests.post(config.ADD_TO_BASKET_URL, headers=self.headers, cookies=self.cookies, json=data_to_add)
            response.raise_for_status()
            logging.info(f"Item {item['offerId']} added to basket successfully!")
            return True
        except requests.RequestException as e:
            logging.error(f"Failed to add item to basket. Status Code: {e.response.status_code if e.response else 'N/A'}")
            return False

    @staticmethod
    def _get_item_identifiers(item: Dict[str, Any]) -> Dict[str, str]:
        """Extracts necessary identifiers from an item for API calls."""
        return {
            "offerHistoryItemId": item["singleOffer"]["historyItemId"],
            "offerUuid": item['offerLink'].split('offerUuid=')[1].split('&')[0]
        }

class TelegramNotifier:
    """Handles sending notifications via Telegram."""
    def __init__(self, token: str, chat_ids: List[str]):
        if not token:
            logging.error("Telegram BOT_TOKEN is not configured. Notifications will be disabled.")
            self.bot = None
        else:
            self.bot = telebot.TeleBot(token)
        # Filter out empty strings that might result from a blank CHAT_IDS env var
        self.chat_ids = [chat_id for chat_id in chat_ids if chat_id]

    def send_item_notification(self, item: Dict[str, Any]):
        """Formats and sends a notification for a found item."""
        if not self.bot or not self.chat_ids:
            logging.warning("Cannot send notification, bot or chat_ids not configured.")
            return

        item_name = item['extendedProductInformation']['localizedName']
        item_price = float(item['singleOffer']['itemPrice'])
        offer_link = "https://skinbaron.de/en" + item['offerLink']
        item_wear = item["singleOffer"]["wearPercent"] / 100
        item_image_url = item["singleOffer"]["imageUrl"]
        stickers_list = [s["localizedName"] for s in item["singleOffer"].get("stickers", [])]

        message_text = (
            f"**{item_name}**\n\n"
            f"**Price:** {item_price} EUR\n"
            f"**Wear:** {item_wear:.4f}\n"
            f"**Stickers:** {', '.join(stickers_list) if stickers_list else 'None'}\n\n"
            f"[View on SkinBaron]({offer_link})"
        )

        for chat_id in self.chat_ids:
            try:
                self.bot.send_photo(
                    chat_id=chat_id,
                    photo=item_image_url,
                    caption=message_text,
                    parse_mode="Markdown"
                )
                logging.info(f"Sent notification for {item_name} to chat_id {chat_id}")
            except Exception as e:
                logging.error(f"Failed to send notification to {chat_id}: {e}")

class PersistenceManager:
    """Manages the state of posted items to avoid duplicates."""
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.posted_items = self._load()

    def _load(self) -> set:
        if os.path.exists(self.filepath):
            with open(self.filepath, 'r') as f:
                return set(json.load(f))
        return set()

    def save(self):
        with open(self.filepath, 'w') as f:
            json.dump(list(self.posted_items), f)

    def add(self, item_link: str):
        self.posted_items.add(item_link)
        self.save()

    def is_posted(self, item_link: str) -> bool:
        return item_link in self.posted_items

class ItemProcessor:
    """Processes items against float and sticker criteria."""
    def __init__(self, floats_criteria: List[Dict], stickers_criteria: List[Dict]):
        self.floats = floats_criteria
        self.stickers = stickers_criteria

    def find_matching_item(self, items: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Iterates through items and returns the first one that matches the criteria."""
        for item in items:
            if 'singleOffer' not in item:
                continue

            item_price = float(item['singleOffer']['itemPrice'])
            item_name = item['extendedProductInformation']['localizedName']
            item_exterior = item['singleOffer'].get('localizedExteriorName', '')
            full_item_name = f"{item_name} {item_exterior}".strip()
            item_wear = item["singleOffer"].get("wearPercent", 0) / 100
            item_sticker_names = [s["localizedName"] for s in item["singleOffer"].get("stickers", [])]

            # Check float criteria
            float_match = any(
                f['item_name'] == full_item_name and item_price <= f['max_item_price'] and item_wear <= f.get('max_float', 1)
                for f in self.floats
            )

            # Check sticker criteria
            sticker_match = any(
                s['sticker_name'] in item_sticker_names and item_sticker_names.count(s['sticker_name']) >= s['count'] and item_price <= s['max_item_price']
                for s in self.stickers
            )

            if float_match or sticker_match:
                logging.info(f"Found matching item: {full_item_name}")
                return item
        return None

class ParserApp:
    """Orchestrates the parsing application."""
    def __init__(self):
        self.api = SkinBaronAPI(config.COOKIES, config.HEADERS_FOR_ADD)
        self.notifier = TelegramNotifier(config.BOT_TOKEN, config.CHAT_IDS)
        self.persistence = PersistenceManager(config.POSTED_ITEMS_FILE)
        
        with open(config.BASE_DATA_FILE, 'r', encoding='utf-8') as f:
            base_data = json.load(f)
        
        self.processor = ItemProcessor(
            floats_criteria=base_data.get('floats', []),
            stickers_criteria=base_data.get('stickers', [])
        )

    def run_once(self):
        """Executes one cycle of fetching, processing, and notifying."""
        logging.info("Starting new parsing cycle...")
        
        sticker_items = self.api.fetch_offers(config.STICKER_URL)
        time.sleep(config.API_COOLDOWN_SECONDS)
        new_items = self.api.fetch_offers(config.NEW_ITEMS_URL)
        
        all_items = sticker_items + new_items
        
        matching_item = self.processor.find_matching_item(all_items)

        if matching_item and not self.persistence.is_posted(matching_item['offerLink']):
            self.notifier.send_item_notification(matching_item)
            if self.api.add_to_basket(matching_item):
                self.persistence.add(matching_item['offerLink'])
        else:
            logging.info("No new matching items found in this cycle.")

    def start(self):
        """Starts the continuous loop for the parser."""
        while True:
            try:
                self.run_once()
            except Exception as e:
                logging.critical(f"An unhandled exception occurred in the main loop: {e}", exc_info=True)
            
            logging.debug(f"Cycle finished. Waiting for {config.CYCLE_COOLDOWN_SECONDS} seconds.")
            time.sleep(config.CYCLE_COOLDOWN_SECONDS)

if __name__ == '__main__':
    app = ParserApp()
    app.start()