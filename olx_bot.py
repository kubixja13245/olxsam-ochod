import json
import os
import statistics
import requests

# --- KONFIGURACJA (Telegram) ---
# Możesz wpisać wprost tutaj albo ustawić w GitHub Secrets
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "TWOJ_TOKEN_Z_BOTFATHER")
CHAT_ID = os.getenv("CHAT_ID", "TWOJE_CHAT_ID")

SEEN_FILE = "seen_offers.json"

# Słówka, których obecność w tytule odrzuca ogłoszenie (często fałszywe niskie ceny)
BANNED_WORDS = ["cesja", "leasing", "wynajem", "na części", "na czesci", "sprzedam silnik", "skup"]

# --- KONFIGURACJA WYSZUKIWAŃ ---
# Możesz dodać tyle modeli, ile chcesz
SEARCH_CONFIGS = [
    {
        "name": "Audi A4 B8 (2008-2012)",
        "query": "audi a4 b8",
        "min_year": 2008,
        "max_year": 2012,
        "max_price": 20000,         # Twardy limit ceny w zł (np. tylko do 20k)
        "discount_threshold": 0.30, # 30% taniej niż mediana rynkowa
        "region_id": None,          # np. 11 = pomorskie (lub None = cała Polska)
    },
    {
        "name": "Volkswagen Golf VI / VII",
        "query": "volkswagen golf",
        "min_year": 2009,
        "max_year": 2015,
        "max_price": 20000,
        "discount_threshold": 0.30,
        "region_id": None,
    },
    {
        "name": "VW Golf VI / VII (2009-2015)",
        "query": "volkswagen golf",
        "min_year": 2009,
        "max_year": 2015,
        "max_price": 20000,
        "discount_threshold": 0.30,
        "region_id": None,
    },
    {
        "name": "VW Passat B6 / B7 (2007-2014)",
        "query": "volkswagen passat",
        "min_year": 2007,
        "max_year": 2014,
        "max_price": 20000,
        "discount_threshold": 0.30,
        "region_id": None,
    },
    {
        "name": "VW Tiguan I (2008-2014)",
        "query": "volkswagen tiguan",
        "min_year": 2008,
        "max_year": 2014,
        "max_price": 20000,
        "discount_threshold": 0.30,
        "region_id": None,
    },
    {
        "name": "VW Polo V (2009-2015)",
        "query": "volkswagen polo",
        "min_year": 2009,
        "max_year": 2015,
        "max_price": 20000,
        "discount_threshold": 0.30,
        "region_id": None,
    },

    # --- GRUPA VAG: AUDI ---
    {
        "name": "Audi A4 B8 (2008-2013)",
        "query": "audi a4 b8",
        "min_year": 2008,
        "max_year": 2013,
        "max_price": 20000,
        "discount_threshold": 0.30,
        "region_id": None,
    },
    {
        "name": "Audi A3 8P (2006-2012)",
        "query": "audi a3",
        "min_year": 2006,
        "max_year": 2012,
        "max_price": 20000,
        "discount_threshold": 0.30,
        "region_id": None,
    },
    {
        "name": "Audi A6 C6 (2006-2011)",
        "query": "audi a6 c6",
        "min_year": 2006,
        "max_year": 2011,
        "max_price": 20000,
        "discount_threshold": 0.30,
        "region_id": None,
    },

    # --- GRUPA VAG: SKODA & SEAT ---
    {
        "name": "Skoda Octavia II / III (2008-2015)",
        "query": "skoda octavia",
        "min_year": 2008,
        "max_year": 2015,
        "max_price": 20000,
        "discount_threshold": 0.30,
        "region_id": None,
    },
    {
        "name": "Skoda Fabia II / III (2009-2016)",
        "query": "skoda fabia",
        "min_year": 2009,
        "max_year": 2016,
        "max_price": 20000,
        "discount_threshold": 0.30,
        "region_id": None,
    },
    {
        "name": "Skoda Superb II (2008-2014)",
        "query": "skoda superb",
        "min_year": 2008,
        "max_year": 2014,
        "max_price": 20000,
        "discount_threshold": 0.30,
        "region_id": None,
    },
    {
        "name": "Seat Leon II / III (2007-2015)",
        "query": "seat leon",
        "min_year": 2007,
        "max_year": 2015,
        "max_price": 20000,
        "discount_threshold": 0.30,
        "region_id": None,
    },
    {
        "name": "Seat Ibiza IV (2008-2015)",
        "query": "seat ibiza",
        "min_year": 2008,
        "max_year": 2015,
        "max_price": 20000,
        "discount_threshold": 0.30,
        "region_id": None,
    },

    # --- BMW ---
    {
        "name": "BMW Seria 3 E90/E91 (2006-2011)",
        "query": "bmw e90",
        "min_year": 2006,
        "max_year": 2011,
        "max_price": 20000,
        "discount_threshold": 0.30,
        "region_id": None,
    },
    {
        "name": "BMW Seria 1 E87 (2005-2011)",
        "query": "bmw e87",
        "min_year": 2005,
        "max_year": 2011,
        "max_price": 20000,
        "discount_threshold": 0.30,
        "region_id": None,
    },
    {
        "name": "BMW Seria 5 E60/E61 (2005-2010)",
        "query": "bmw e60",
        "min_year": 2005,
        "max_year": 2010,
        "max_price": 20000,
        "discount_threshold": 0.30,
        "region_id": None,
    },
    {
        "name": "BMW X3 E83 (2005-2010)",
        "query": "bmw x3",
        "min_year": 2005,
        "max_year": 2010,
        "max_price": 20000,
        "discount_threshold": 0.30,
        "region_id": None,
    },

    # --- HYUNDAI ---
    {
        "name": "Hyundai i30 (2008-2015)",
        "query": "hyundai i30",
        "min_year": 2008,
        "max_year": 2015,
        "max_price": 20000,
        "discount_threshold": 0.30,
        "region_id": None,
    },
    {
        "name": "Hyundai i20 (2009-2016)",
        "query": "hyundai i20",
        "min_year": 2009,
        "max_year": 2016,
        "max_price": 20000,
        "discount_threshold": 0.30,
        "region_id": None,
    },
    {
        "name": "Hyundai ix35 (2010-2015)",
        "query": "hyundai ix35",
        "min_year": 2010,
        "max_year": 2015,
        "max_price": 20000,
        "discount_threshold": 0.30,
        "region_id": None,
    },
    {
        "name": "Hyundai i40 (2011-2016)",
        "query": "hyundai i40",
        "min_year": 2011,
        "max_year": 2016,
        "max_price": 20000,
        "discount_threshold": 0.30,
        "region_id": None,
    },
]

# Jeśli chcesz uruchamiać skrypt w kółko na swoim komputerze, ustaw RUN_ONCE = False
RUN_ONCE = os.getenv("RUN_ONCE", "true").lower() == "true"
CHECK_INTERVAL = 600  # co 10 minut (używane tylko gdy RUN_ONCE = False)


def load_seen_offers():
    if os.path.exists(SEEN_FILE):
        try:
            with open(SEEN_FILE, "r", encoding="utf-8") as f:
                return set(json.load(f))
        except Exception:
            return set()
    return set()


def save_seen_offers(seen_set):
    # Zapisujemy max 5000 ostatnich ID, żeby plik nie rósł w nieskończoność
    recent = list(seen_set)[-5000:]
    with open(SEEN_FILE, "w", encoding="utf-8") as f:
        json.dump(recent, f)


def send_telegram_message(text):
    if "TWOJ_TOKEN" in TELEGRAM_TOKEN:
        print(f"[TEST - brak tokenu]\n{text}\n")
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": False,
    }
    try:
        requests.post(url, json=payload, timeout=10)
    except Exception as e:
        print(f"Błąd wysyłania na Telegram: {e}")


def fetch_olx_offers(config):
    url = "https://www.olx.pl/api/v1/offers/"
    params = {
        "category_id": 84,  # Samochody osobowe
        "query": config["query"],
        "limit": 40,
        "sort_by": "created_at:desc",
        "filter_float_year:from": config["min_year"],
        "filter_float_year:to": config["max_year"],
    }
    if config.get("region_id"):
        params["region_id"] = config["region_id"]

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "pl-PL,pl;q=0.9,en-US;q=0.8,en;q=0.7",
        "Referer": "https://www.olx.pl/",
        "Origin": "https://www.olx.pl",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-origin",
    }
    response = requests.get(url, params=params, headers=headers, timeout=15)
    response.raise_for_status()
    return response.json().get("data", [])


def extract_price(offer):
    for param in offer.get("params", []):
        if param.get("key") == "price":
            val = param.get("value", {}).get("value")
            if isinstance(val, (int, float)):
                return float(val)
    return None


def is_banned(title):
    t = title.lower()
    return any(word in t for word in BANNED_WORDS)


def check_offers():
    seen = load_seen_offers()
    new_found = False

    for config in SEARCH_CONFIGS:
        try:
            offers = fetch_olx_offers(config)
            # Do wyliczenia mediany bierzemy wszystkie sensowne ceny dla tego modelu i rocznika
            # (NIE ucinamy ich przez max_price, żeby nie zaniżyć średniej rynkowej!)
            prices = [
                p for o in offers
                if not is_banned(o.get("title", ""))
                and (p := extract_price(o))
                and p > 2000
            ]

            if len(prices) < 5:
                print(f"Za mało ofert dla {config['name']} do wyliczenia mediany.")
                continue

            market_median = statistics.median(prices)
            bargain_limit = market_median * (1 - config["discount_threshold"])
            max_price = config.get("max_price")

            # Skuteczny próg: musi być jednocześnie okazją (np. -30%) ORAZ mieścić się w Twoim budżecie
            effective_limit = min(bargain_limit, max_price) if max_price else bargain_limit

            print(
                f"[{config['name']}] Mediana: {int(market_median)} zł | "
                f"Próg okazji (-{int(config['discount_threshold']*100)}%): {int(bargain_limit)} zł | "
                f"Twój limit: {max_price if max_price else 'brak'} zł"
            )

            for offer in offers:
                offer_id = offer["id"]
                if offer_id in seen:
                    continue
                seen.add(offer_id)

                title = offer.get("title", "Brak tytułu")
                if is_banned(title):
                    continue

                price = extract_price(offer)
                if not price or price < 2000:
                    continue

                if price <= effective_limit:
                    discount_pct = int((1 - price / market_median) * 100)
                    link = offer.get("url", "")
                    city = offer.get("location", {}).get("city", {}).get("name", "")

                    msg = (
                        f"🔥 <b>OKAZJA (-{discount_pct}%)!</b>\n"
                        f"<b>{title}</b>\n"
                        f"💰 Cena: <b>{int(price)} zł</b> (mediana: {int(market_median)} zł)\n"
                        f"📍 Lokalizacja: {city}\n"
                        f"🔗 <a href='{link}'>Zobacz ogłoszenie</a>"
                    )
                    print(f"-> Znaleziono okazję: {title} - {int(price)} zł")
                    send_telegram_message(msg)
                    new_found = True

        except Exception as e:
            print(f"Błąd przy sprawdzaniu {config['name']}: {e}")

    save_seen_offers(seen)
    if not new_found:
        print("Brak nowych okazji w tym cyklu.")


if __name__ == "__main__":
    if RUN_ONCE:
        check_offers()
    else:
        import time
        print("Start monitorowania w pętli...")
        while True:
            check_offers()
            time.sleep(CHECK_INTERVAL)
