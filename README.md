
# SkinBaron Item Parser

This project is a Python application that continuously monitors the SkinBaron marketplace for CS:GO items that match specific criteria (low float value or valuable stickers) and sends real-time notifications via Telegram.

## Features

- **Criteria-Based Filtering**: Monitors items based on user-defined float values and sticker combinations defined in `base.json`.
- **Real-time Notifications**: Uses a Telegram Bot to instantly notify users when a matching item is found.
- **Automatic Carting**: Attempts to automatically add the found item to the user's shopping cart.
- **Robust Monitoring**: Includes a monitoring script (`monitor.py`) to ensure the main parser script is always running.
- **Secure Configuration**: All sensitive data (API keys, auth tokens) is managed outside of the source code using a `.env` file.

## Project Structure

```
parser/
├── .env                # For storing secrets (API keys, etc.)
├── .gitignore          # Specifies files for Git to ignore
├── README.md           # This file
├── base.json           # User-defined item search criteria
├── config.py           # Application configuration and constants
├── main.py             # The main parser application logic
├── monitor.py          # A script to keep the main application running
└── requirements.txt    # Project dependencies
```

## Setup and Installation

1.  **Clone the repository:**
    ```bash
    git clone <your-repo-url>
    cd parser
    ```

2.  **Create a virtual environment (recommended):**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows use `venv\Scripts\activate`
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure secrets:**
    - Create a file named `.env` in the root directory.
    - Add your secret keys to it by copying the format from the example below:
    ```
    BOT_TOKEN="your_telegram_bot_token"
    AUTHID="your_skinbaron_authid_cookie_value"
    CHAT_IDS="chat_id_1,chat_id_2"
    ```

5.  **Define search criteria:**
    - Edit the `base.json` file to specify the items you want to search for.

## System Architecture

The application is composed of two main scripts working together: a `monitor` and the core `parser`. This design ensures the application is resilient and automatically recovers from crashes.

```mermaid
graph TD
    subgraph "User's Local Machine"
        direction LR
        
        subgraph "Process Management"
            User -- "runs" --> Monitor[monitor.py<br>(ScriptMonitor)]
            Monitor -- "Launches & Restarts" --> MainApp[main.py<br>(ParserApp)]
        end

        subgraph "Core Parser Logic (main.py)"
            MainApp -- "uses" --> API[SkinBaronAPI]
            MainApp -- "uses" --> Processor[ItemProcessor]
            MainApp -- "uses" --> Notifier[TelegramNotifier]
            MainApp -- "uses" --> Persistence[PersistenceManager]
        end

        subgraph "Configuration & Data Files"
            direction TB
            MainApp -- "reads" --> Config[config.py]
            Config -- "loads secrets from" --> EnvFile[.env]
            Processor -- "reads criteria from" --> BaseJSON[base.json]
            Persistence -- "reads/writes state to" --> PostedJSON[posted_items.json]
            MainApp & Monitor -- "write logs to" --> LogFiles[*.log]
        end
    end

    subgraph "External Services"
        direction TB
        SkinBaron[SkinBaron API]
        Telegram[Telegram Bot API]
    end

    %% Connections
    API -- "GET /FilterOffers<br>POST /ShoppingCart/Add" --> SkinBaron
    Notifier -- "POST /sendPhoto" --> Telegram
```


## Usage

To run the parser with automatic restarting, use the monitor script:

```bash
python monitor.py
```

To run the parser for a single session (e.g., for debugging):

```bash
python main.py

```
