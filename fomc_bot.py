import requests
from datetime import datetime

########################################
# CONFIG À PERSONNALISER
########################################
import os

NOTION_API_KEY = os.getenv("NOTION_API_KEY")
DATABASE_ID = os.getenv("DATABASE_ID")
########################################
# 1. ICI ON REMPLIT LE FOMC DU JOUR
# (un jour on branchera ça à une source auto,
# pour l'instant c'est écrit en dur pour l'exemple)
########################################

def get_fomc_data():
    """
    Cette fonction doit renvoyer les infos du dernier FOMC.
    À terme ça viendra d'une source actu.
    Pour l'instant je te mets un exemple typique dovish / pause de taux.
    Le jour J tu remplacerais ces valeurs par ce que le marché a sorti.
    Après on automatisera cette partie.
    """
    return {
        "rate_decision": "Hold (No Change)",        # ou "Hike (+0.25%)" / "Cut (-0.25%)"
        "tone": "Dovish 🕊️",                       # "Hawkish 🦅" / "Neutral" / "Dovish 🕊️"
        "key_phrases": "We are seeing disinflation and signs of soft landing.",
        "usd_bias": "USD Bearish",                  # "USD Bullish", "USD Flat", "USD Bearish"
        "risk_assets_bias": "Risk ON ✅",           # "Risk ON ✅", "Chop / Wait 🤏", "Risk OFF ❌"
        "notes_powell": "Policy is sufficiently restrictive.",
        "btc_move_30m": 2.4,                        # % move BTC 30 min après
        "nasdaq_move_30m": 1.1,                     # % move Nasdaq 30 min après
        "gold_move_30m": 0.8,                       # % move or 30 min après
        "trade_plan": "Chercher un long BTC sur pullback première mèche rouge M5."
    }

########################################
# 2. LOGIQUE D'INTERPRÉTATION AUTOMATIQUE
########################################

def build_market_read(rate_decision, tone):
    # Cette fonction génère le texte "Market Read" tout seul
    if "Hike" in rate_decision and "Hawkish" in tone:
        return "Politique restrictive. USD fort. Pression baissière sur actions/crypto. Mode défense."
    if "Hold" in rate_decision and "Dovish" in tone:
        return "Pause + discours doux. Probabilité de baisse future. Risk ON (Nasdaq, BTC). USD sous pression."
    if "Cut" in rate_decision and "Dovish" in tone:
        return "Assouplissement clair. Liquidité qui revient. Fort bull case sur actifs risqués et or."
    return "Message mitigé. Attendre la conf Powell + la 1ère clôture H1 avant de rentrer."

########################################
# 3. ENVOI À NOTION
########################################

def push_to_notion(fomc):
    market_read = build_market_read(fomc["rate_decision"], fomc["tone"])

    url = "https://api.notion.com/v1/pages"
    headers = {
        "Authorization": f"Bearer {NOTION_API_KEY}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28"
    }

    data = {
        "parent": { "database_id": DATABASE_ID },
        "properties": {
            "Meeting Date": {
                "date": {"start": datetime.now().strftime("%Y-%m-%d")}
            },
            "Rate Decision": {
                "select": {"name": fomc["rate_decision"]}
            },
            "Tone": {
                "select": {"name": fomc["tone"]}
            },
            "Key Phrases": {
                "rich_text": [{"text": {"content": fomc["key_phrases"]}}]
            },
            "Market Read": {
                "rich_text": [{"text": {"content": market_read}}]
            },
            "USD Bias": {
                "select": {"name": fomc["usd_bias"]}
            },
            "Risk Assets Bias": {
                "select": {"name": fomc["risk_assets_bias"]}
            },
            "Notes Powell": {
                "rich_text": [{"text": {"content": fomc["notes_powell"]}}]
            },
            "BTC Reaction 30m": {
                "number": fomc["btc_move_30m"]
            },
            "NASDAQ Reaction 30m": {
                "number": fomc["nasdaq_move_30m"]
            },
            "Gold Reaction 30m": {
                "number": fomc["gold_move_30m"]
            },
            "Trade Plan": {
                "rich_text": [{"text": {"content": fomc["trade_plan"]}}]
            },
        }
    }

    r = requests.post(url, headers=headers, json=data)
    print("Status:", r.status_code)
    print("Response:", r.text)

########################################
# 4. MAIN
########################################

if __name__ == "__main__":
    fomc_data = get_fomc_data()
    push_to_notion(fomc_data)