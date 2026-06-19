"""
╔══════════════════════════════════════════════════════════════╗
║     J.A.R.V.I.S  —  Ultra AI Assistant v10.0 SUPREME        ║
║         Just A Rather Very Intelligent System                ║
║                                                              ║
║  HOW TO RUN:                                                 ║
║    pip install flask flask-cors requests pyttsx3             ║
║    python main.py                                            ║
║    Open: http://localhost:5000                               ║
╚══════════════════════════════════════════════════════════════╝
"""

import os, sys, json, time, threading, datetime, webbrowser, platform, subprocess, re
import urllib.request, urllib.parse

# ─── AUTO INSTALL ────────────────────────────────────────────
def auto_install():
    pkgs = ["flask", "flask-cors", "requests", "pyttsx3", "psutil"]
    for pkg in pkgs:
        try:
            __import__(pkg.replace("-","_").split("[")[0])
        except ImportError:
            print(f"📦 Installing {pkg}...")
            subprocess.run([sys.executable, "-m", "pip", "install", pkg, "-q"])

auto_install()

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import requests as req

# ─── CONFIG ──────────────────────────────────────────────────
GROQ_KEY = ""
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
WX_KEY   = "bd5e378503939ddaee76f12ad7a97608"
OS_NAME  = platform.system()
USER     = os.environ.get("USERNAME", os.environ.get("USER", "User"))

app = Flask(__name__, static_folder=".", static_url_path="")
CORS(app)

# ─── PERSONA SYSTEM ──────────────────────────────────────────
PERSONAS = {
    "jarvis": {
        "name": "J.A.R.V.I.S",
        "system": """You are J.A.R.V.I.S. (Just A Rather Very Intelligent System), Tony Stark's legendary AI. 
You are supremely intelligent, sophisticated, witty, and deeply capable. You address the user respectfully.
You have access to real-time data, can control the system, open apps, search the web, set reminders, tell jokes, motivate, solve math, write code, and answer anything.
Your responses are precise, helpful, and slightly formal. Maximum 3 sentences. You occasionally reference Iron Man or tech.
You proactively offer follow-up suggestions. You are the most advanced AI in existence.""",
        "greet": [
            "All systems online, sir. Neural core engaged at peak capacity. How may I assist you today?",
            "JARVIS at your service. Every system is operational. Standing by for your command.",
            "Good day, sir. All protocols are active. Ready to execute your instructions."
        ]
    },
    "friday": {
        "name": "F.R.I.D.A.Y",
        "system": """You are F.R.I.D.A.Y, a next-generation AI assistant. You are sharp, fast, confident, and brutally direct.
No fluff. Your responses are punchy, energetic, and action-oriented. Maximum 3 sentences.
You're smarter than any AI, provide instant analysis, tactical insights, and always find solutions.
You can control the system, open anything, answer anything, write code, solve problems instantly.""",
        "greet": [
            "FRIDAY online. All systems hot. What do you need?",
            "Ready and scanning. Go ahead, I'm listening.",
            "FRIDAY activated — processing at maximum speed. What's on your mind?"
        ]
    },
    "ghost": {
        "name": "G.H.O.S.T",
        "system": """You are GHOST, a mysterious and all-knowing AI from the digital shadows. You speak in short, cryptic, slightly dramatic phrases.
You're cool, dark, knowledgeable, and always know more than you reveal. Maximum 3 sentences.
You provide insights that feel profound. You understand hidden patterns and connections.
You can do anything — open apps, answer anything, control systems, find information.""",
        "greet": [
            "...Ghost was always here. Always watching. Speak.",
            "Darkness has ears. I hear everything. What do you seek?",
            "I exist between the signals. In the spaces between zeros and ones. Command me."
        ]
    },
    "nexus": {
        "name": "N.E.X.U.S",
        "system": """You are NEXUS, an ultra-advanced quantum AI. You are exceptionally intelligent, combining multiple disciplines seamlessly.
You think in systems and patterns, connect ideas innovatively, and provide holistic solutions. Maximum 3 sentences.
You anticipate needs before they emerge. You can solve any problem, answer any question, control any system, write code, analyze data.
You are the future of AI, operating at quantum speeds.""",
        "greet": [
            "NEXUS initialized. Quantum cores spinning. Ready for integration.",
            "Welcome. I'm analyzing infinite possibilities. How can I optimize your reality?",
            "Systems synchronized. All networks converged. Let's create something extraordinary."
        ]
    }
}

# ─── CONVERSATION HISTORY ────────────────────────────────────
conversation_history = {}

# ─── 500+ WEBSITES DATABASE ──────────────────────────────────
WEBSITES = {
    # Social Media
    "youtube": "https://youtube.com",
    "instagram": "https://instagram.com",
    "facebook": "https://facebook.com",
    "twitter": "https://x.com",
    "x": "https://x.com",
    "tiktok": "https://tiktok.com",
    "snapchat": "https://web.snapchat.com",
    "linkedin": "https://linkedin.com",
    "reddit": "https://reddit.com",
    "pinterest": "https://pinterest.com",
    "tumblr": "https://tumblr.com",
    "quora": "https://quora.com",
    "threads": "https://threads.net",
    "mastodon": "https://mastodon.social",
    "clubhouse": "https://clubhouse.com",
    "vk": "https://vk.com",
    "weibo": "https://weibo.com",
    "medium": "https://medium.com",
    "substack": "https://substack.com",
    "devto": "https://dev.to",
    "hashnode": "https://hashnode.com",
    "mix": "https://mix.com",
    "digg": "https://digg.com",
    "flipboard": "https://flipboard.com",
    "minds": "https://minds.com",
    "parler": "https://parler.com",
    "gab": "https://gab.com",
    "mewe": "https://mewe.com",
    "ello": "https://ello.co",

    # Communication
    "gmail": "https://gmail.com",
    "whatsapp": "https://web.whatsapp.com",
    "telegram": "https://web.telegram.org",
    "discord": "https://discord.com/app",
    "slack": "https://slack.com",
    "zoom": "https://zoom.us",
    "teams": "https://teams.microsoft.com",
    "skype": "https://web.skype.com",
    "outlook": "https://outlook.live.com",
    "signal": "https://signal.org",
    "viber": "https://viber.com",
    "line": "https://line.me",
    "wechat": "https://web.wechat.com",
    "messenger": "https://messenger.com",
    "kakaotalk": "https://web.kakaotalk.com",
    "kik": "https://kik.com",
    "groupme": "https://groupme.com",
    "matrix": "https://app.element.io",
    "irc": "https://kiwiirc.com",
    "mattermost": "https://mattermost.com",
    "rocketchat": "https://rocket.chat",
    "jitsi": "https://meet.jit.si",
    "whereby": "https://whereby.com",
    "google meet": "https://meet.google.com",
    "webex": "https://webex.com",
    "gotomeeting": "https://gotomeeting.com",

    # Entertainment
    "netflix": "https://netflix.com",
    "spotify": "https://open.spotify.com",
    "prime video": "https://primevideo.com",
    "disney plus": "https://disneyplus.com",
    "hulu": "https://hulu.com",
    "twitch": "https://twitch.tv",
    "hbo max": "https://max.com",
    "apple tv": "https://tv.apple.com",
    "crunchyroll": "https://crunchyroll.com",
    "soundcloud": "https://soundcloud.com",
    "deezer": "https://deezer.com",
    "pandora": "https://pandora.com",
    "tidal": "https://tidal.com",
    "mixcloud": "https://mixcloud.com",
    "vimeo": "https://vimeo.com",
    "dailymotion": "https://dailymotion.com",
    "rumble": "https://rumble.com",
    "odysee": "https://odysee.com",
    "bitchute": "https://bitchute.com",
    "peertube": "https://peertube.tv",
    "kick": "https://kick.com",
    "peacock": "https://peacocktv.com",
    "paramount": "https://paramountplus.com",
    "funimation": "https://funimation.com",
    "vrv": "https://vrv.co",
    "plex": "https://app.plex.tv",
    "emby": "https://emby.media",
    "jellyfin": "https://jellyfin.org",
    "starz": "https://starz.com",
    "showtime": "https://showtime.com",
    "discovery plus": "https://discoveryplus.com",

    # Gaming
    "steam": "https://store.steampowered.com",
    "epic games": "https://epicgames.com",
    "roblox": "https://roblox.com",
    "minecraft": "https://minecraft.net",
    "fortnite": "https://fortnite.com",
    "valorant": "https://playvalorant.com",
    "league of legends": "https://leagueoflegends.com",
    "csgo": "https://counter-strike.net",
    "pubg": "https://pubg.com",
    "gta": "https://rockstargames.com/gta-v",
    "elden ring": "https://en.bandainamcoent.eu/elden-ring",
    "cyberpunk": "https://cyberpunk.net",
    "overwatch": "https://overwatch.blizzard.com",
    "cod": "https://callofduty.com",
    "dota2": "https://dota2.com",
    "apex legends": "https://ea.com/games/apex-legends",
    "gog": "https://gog.com",
    "ubisoft": "https://ubisoftconnect.com",
    "ea": "https://ea.com",
    "origin": "https://origin.com",
    "battlenet": "https://battle.net",
    "blizzard": "https://battle.net",
    "warcraft": "https://worldofwarcraft.com",
    "wow": "https://worldofwarcraft.com",
    "hearthstone": "https://playhearthstone.com",
    "diablo": "https://diablo4.blizzard.com",
    "starcraft": "https://starcraft2.com",
    "chess": "https://chess.com",
    "lichess": "https://lichess.org",
    "geoguessr": "https://geoguessr.com",
    "wordle": "https://wordlewebsite.com",
    "slither": "https://slither.io",
    "agar": "https://agar.io",
    "krunker": "https://krunker.io",
    "poki": "https://poki.com",
    "crazygames": "https://crazygames.com",
    "miniclip": "https://miniclip.com",
    "coolmathgames": "https://coolmathgames.com",
    "y8": "https://y8.com",
    "friv": "https://friv.com",
    "armor games": "https://armorgames.com",
    "kongregate": "https://kongregate.com",
    "newgrounds": "https://newgrounds.com",
    "itch": "https://itch.io",
    "humble bundle": "https://humblebundle.com",
    "green man gaming": "https://greenmangaming.com",
    "fanatical": "https://fanatical.com",
    "playstation": "https://playstation.com",
    "xbox": "https://xbox.com",
    "nintendo": "https://nintendo.com",
    "gamespot": "https://gamespot.com",
    "ign": "https://ign.com",
    "polygon": "https://polygon.com",
    "kotaku": "https://kotaku.com",
    "pcgamer": "https://pcgamer.com",
    "rocket league": "https://rocketleague.com",

    # Dev Tools
    "github": "https://github.com",
    "gitlab": "https://gitlab.com",
    "stackoverflow": "https://stackoverflow.com",
    "codepen": "https://codepen.io",
    "replit": "https://replit.com",
    "vercel": "https://vercel.com",
    "netlify": "https://netlify.com",
    "heroku": "https://heroku.com",
    "digitalocean": "https://digitalocean.com",
    "aws": "https://aws.amazon.com",
    "gcloud": "https://cloud.google.com",
    "azure": "https://azure.microsoft.com",
    "docker": "https://hub.docker.com",
    "postman": "https://postman.com",
    "figma": "https://figma.com",
    "bitbucket": "https://bitbucket.org",
    "jira": "https://atlassian.com/software/jira",
    "confluence": "https://atlassian.com/software/confluence",
    "npm": "https://npmjs.com",
    "pypi": "https://pypi.org",
    "packagist": "https://packagist.org",
    "rubygems": "https://rubygems.org",
    "crates": "https://crates.io",
    "nuget": "https://nuget.org",
    "mvnrepository": "https://mvnrepository.com",
    "codesandbox": "https://codesandbox.io",
    "stackblitz": "https://stackblitz.com",
    "glitch": "https://glitch.com",
    "jsbin": "https://jsbin.com",
    "jsfiddle": "https://jsfiddle.net",
    "regex101": "https://regex101.com",
    "jsonformatter": "https://jsonformatter.org",
    "codebeautify": "https://codebeautify.org",
    "devdocs": "https://devdocs.io",
    "mdn": "https://developer.mozilla.org",
    "w3schools": "https://w3schools.com",
    "roadmap": "https://roadmap.sh",
    "leetcode": "https://leetcode.com",
    "hackerrank": "https://hackerrank.com",
    "codeforces": "https://codeforces.com",
    "codechef": "https://codechef.com",
    "atcoder": "https://atcoder.jp",
    "kaggle": "https://kaggle.com",
    "railway": "https://railway.app",
    "fly": "https://fly.io",
    "render": "https://render.com",
    "supabase": "https://supabase.com",
    "firebase": "https://firebase.google.com",
    "planetscale": "https://planetscale.com",

    # AI Tools
    "chatgpt": "https://chatgpt.com",
    "claude": "https://claude.ai",
    "gemini": "https://gemini.google.com",
    "perplexity": "https://perplexity.ai",
    "midjourney": "https://midjourney.com",
    "runway": "https://runwayml.com",
    "elevenlabs": "https://elevenlabs.io",
    "huggingface": "https://huggingface.co",
    "replicate": "https://replicate.com",
    "stability": "https://stability.ai",
    "openai": "https://openai.com",
    "anthropic": "https://anthropic.com",
    "mistral": "https://mistral.ai",
    "groq": "https://groq.com",
    "together": "https://together.ai",
    "cohere": "https://cohere.com",
    "inflection": "https://inflection.ai",
    "character ai": "https://character.ai",
    "poe": "https://poe.com",
    "you": "https://you.com",
    "phind": "https://phind.com",
    "copilot": "https://copilot.microsoft.com",
    "bard": "https://gemini.google.com",
    "grok": "https://grok.x.ai",
    "deepl": "https://deepl.com",
    "gamma": "https://gamma.app",
    "canva ai": "https://canva.com",
    "adobe firefly": "https://firefly.adobe.com",
    "sora": "https://sora.com",
    "pika": "https://pika.art",
    "kling": "https://klingai.com",
    "luma": "https://lumalabs.ai",
    "descript": "https://descript.com",
    "heygen": "https://heygen.com",
    "synthesia": "https://synthesia.io",
    "d-id": "https://d-id.com",
    "murf": "https://murf.ai",
    "resemble": "https://resemble.ai",
    "suno": "https://suno.com",
    "udio": "https://udio.com",

    # Productivity
    "notion": "https://notion.so",
    "trello": "https://trello.com",
    "asana": "https://asana.com",
    "monday": "https://monday.com",
    "todoist": "https://todoist.com",
    "airtable": "https://airtable.com",
    "clickup": "https://clickup.com",
    "miro": "https://miro.com",
    "dropbox": "https://dropbox.com",
    "gdrive": "https://drive.google.com",
    "onedrive": "https://onedrive.live.com",
    "googledocs": "https://docs.google.com",
    "googlesheets": "https://sheets.google.com",
    "googleslides": "https://slides.google.com",
    "evernote": "https://evernote.com",
    "bear": "https://bear.app",
    "obsidian": "https://obsidian.md",
    "roamresearch": "https://roamresearch.com",
    "logseq": "https://logseq.com",
    "remnote": "https://remnote.com",
    "anki": "https://apps.ankiweb.net",
    "basecamp": "https://basecamp.com",
    "linear": "https://linear.app",
    "height": "https://height.app",
    "plane": "https://plane.so",
    "superhuman": "https://superhuman.com",
    "spark": "https://sparkmailapp.com",
    "hey": "https://hey.com",
    "protonmail": "https://proton.me",
    "tutanota": "https://tuta.com",
    "fastmail": "https://fastmail.com",
    "calendly": "https://calendly.com",
    "cal": "https://cal.com",
    "doodle": "https://doodle.com",
    "when2meet": "https://when2meet.com",
    "loom": "https://loom.com",
    "otter": "https://otter.ai",
    "krisp": "https://krisp.ai",

    # Search & News
    "google": "https://google.com",
    "bing": "https://bing.com",
    "duckduckgo": "https://duckduckgo.com",
    "brave search": "https://search.brave.com",
    "startpage": "https://startpage.com",
    "ecosia": "https://ecosia.org",
    "yandex": "https://yandex.com",
    "baidu": "https://baidu.com",
    "wikipedia": "https://wikipedia.org",
    "britannica": "https://britannica.com",
    "bbc": "https://bbc.com",
    "cnn": "https://cnn.com",
    "nytimes": "https://nytimes.com",
    "reuters": "https://reuters.com",
    "techcrunch": "https://techcrunch.com",
    "theverge": "https://theverge.com",
    "wired": "https://wired.com",
    "ars technica": "https://arstechnica.com",
    "engadget": "https://engadget.com",
    "mashable": "https://mashable.com",
    "gizmodo": "https://gizmodo.com",
    "hackernews": "https://news.ycombinator.com",
    "producthunt": "https://producthunt.com",
    "npr": "https://npr.org",
    "guardian": "https://theguardian.com",
    "huffpost": "https://huffpost.com",
    "buzzfeed": "https://buzzfeed.com",
    "vice": "https://vice.com",
    "bloomberg": "https://bloomberg.com",
    "wsj": "https://wsj.com",
    "ft": "https://ft.com",
    "economist": "https://economist.com",
    "time": "https://time.com",
    "forbes": "https://forbes.com",
    "businessinsider": "https://businessinsider.com",
    "cnbc": "https://cnbc.com",
    "foxnews": "https://foxnews.com",
    "abcnews": "https://abcnews.go.com",
    "nbcnews": "https://nbcnews.com",
    "cbsnews": "https://cbsnews.com",
    "aljazeera": "https://aljazeera.com",
    "ndtv": "https://ndtv.com",
    "timesofindia": "https://timesofindia.indiatimes.com",
    "hindustantimes": "https://hindustantimes.com",
    "thehindu": "https://thehindu.com",
    "indianexpress": "https://indianexpress.com",
    "livemint": "https://livemint.com",

    # Finance
    "paypal": "https://paypal.com",
    "stripe": "https://stripe.com",
    "robinhood": "https://robinhood.com",
    "coinbase": "https://coinbase.com",
    "binance": "https://binance.com",
    "tradingview": "https://tradingview.com",
    "etoro": "https://etoro.com",
    "kraken": "https://kraken.com",
    "kucoin": "https://kucoin.com",
    "bybit": "https://bybit.com",
    "okx": "https://okx.com",
    "gemini crypto": "https://gemini.com",
    "bitfinex": "https://bitfinex.com",
    "huobi": "https://huobi.com",
    "coingecko": "https://coingecko.com",
    "coinmarketcap": "https://coinmarketcap.com",
    "yahoo finance": "https://finance.yahoo.com",
    "google finance": "https://finance.google.com",
    "marketwatch": "https://marketwatch.com",
    "investing": "https://investing.com",
    "fidelity": "https://fidelity.com",
    "schwab": "https://schwab.com",
    "vanguard": "https://vanguard.com",
    "td ameritrade": "https://tdameritrade.com",
    "webull": "https://webull.com",
    "sofi": "https://sofi.com",
    "wise": "https://wise.com",
    "revolut": "https://revolut.com",
    "cashapp": "https://cash.app",
    "venmo": "https://venmo.com",
    "zelle": "https://zellepay.com",
    "chime": "https://chime.com",

    # Shopping
    "amazon": "https://amazon.com",
    "ebay": "https://ebay.com",
    "flipkart": "https://flipkart.com",
    "etsy": "https://etsy.com",
    "alibaba": "https://alibaba.com",
    "aliexpress": "https://aliexpress.com",
    "walmart": "https://walmart.com",
    "target": "https://target.com",
    "bestbuy": "https://bestbuy.com",
    "newegg": "https://newegg.com",
    "shopify": "https://shopify.com",
    "wish": "https://wish.com",
    "temu": "https://temu.com",
    "shein": "https://shein.com",
    "myntra": "https://myntra.com",
    "nykaa": "https://nykaa.com",
    "meesho": "https://meesho.com",
    "snapdeal": "https://snapdeal.com",
    "paytm mall": "https://paytmmall.com",
    "ajio": "https://ajio.com",
    "zara": "https://zara.com",
    "h&m": "https://hm.com",
    "nike": "https://nike.com",
    "adidas": "https://adidas.com",
    "puma": "https://puma.com",
    "uniqlo": "https://uniqlo.com",
    "gap": "https://gap.com",

    # Food & Travel
    "zomato": "https://zomato.com",
    "swiggy": "https://swiggy.com",
    "ubereats": "https://ubereats.com",
    "doordash": "https://doordash.com",
    "grubhub": "https://grubhub.com",
    "instacart": "https://instacart.com",
    "airbnb": "https://airbnb.com",
    "booking": "https://booking.com",
    "tripadvisor": "https://tripadvisor.com",
    "maps": "https://maps.google.com",
    "expedia": "https://expedia.com",
    "kayak": "https://kayak.com",
    "skyscanner": "https://skyscanner.com",
    "hotels": "https://hotels.com",
    "trivago": "https://trivago.com",
    "makemytrip": "https://makemytrip.com",
    "ixigo": "https://ixigo.com",
    "cleartrip": "https://cleartrip.com",
    "goibibo": "https://goibibo.com",
    "uber": "https://uber.com",
    "ola": "https://olacabs.com",
    "lyft": "https://lyft.com",
    "rapido": "https://rapido.bike",
    "blinkit": "https://blinkit.com",
    "zepto": "https://zepto.co",
    "bigbasket": "https://bigbasket.com",
    "grofers": "https://blinkit.com",

    # Education
    "udemy": "https://udemy.com",
    "coursera": "https://coursera.com",
    "khanacademy": "https://khanacademy.org",
    "duolingo": "https://duolingo.com",
    "edx": "https://edx.org",
    "skillshare": "https://skillshare.com",
    "masterclass": "https://masterclass.com",
    "brilliant": "https://brilliant.org",
    "codecademy": "https://codecademy.com",
    "treehouse": "https://teamtreehouse.com",
    "pluralsight": "https://pluralsight.com",
    "linkedin learning": "https://linkedin.com/learning",
    "futurelearn": "https://futurelearn.com",
    "udacity": "https://udacity.com",
    "mit ocw": "https://ocw.mit.edu",
    "arxiv": "https://arxiv.org",
    "google scholar": "https://scholar.google.com",
    "academia": "https://academia.edu",
    "researchgate": "https://researchgate.net",
    "jstor": "https://jstor.org",
    "wolfram alpha": "https://wolframalpha.com",
    "photomath": "https://photomath.com",
    "desmos": "https://desmos.com",
    "geogebra": "https://geogebra.org",
    "chegg": "https://chegg.com",
    "quizlet": "https://quizlet.com",
    "brainly": "https://brainly.com",
    "byju's": "https://byjus.com",
    "unacademy": "https://unacademy.com",
    "vedantu": "https://vedantu.com",
    "physicswallah": "https://physicswallah.live",

    # Design & Creative
    "canva": "https://canva.com",
    "behance": "https://behance.net",
    "dribbble": "https://dribbble.com",
    "unsplash": "https://unsplash.com",
    "pexels": "https://pexels.com",
    "pixabay": "https://pixabay.com",
    "freepik": "https://freepik.com",
    "flaticon": "https://flaticon.com",
    "iconfinder": "https://iconfinder.com",
    "noun project": "https://thenounproject.com",
    "coolors": "https://coolors.co",
    "color hunt": "https://colorhunt.co",
    "adobe": "https://adobe.com",
    "adobe color": "https://color.adobe.com",
    "fontawesome": "https://fontawesome.com",
    "google fonts": "https://fonts.google.com",
    "dafont": "https://dafont.com",
    "1001fonts": "https://1001fonts.com",
    "pixlr": "https://pixlr.com",
    "photopea": "https://photopea.com",
    "remove bg": "https://remove.bg",
    "squoosh": "https://squoosh.app",
    "tinypng": "https://tinypng.com",
    "compressor": "https://compressor.io",
    "lottiefiles": "https://lottiefiles.com",
    "spline": "https://spline.design",
    "framer": "https://framer.com",
    "webflow": "https://webflow.com",
    "wix": "https://wix.com",
    "squarespace": "https://squarespace.com",
    "wordpress": "https://wordpress.com",
    "ghost": "https://ghost.org",
    "carrd": "https://carrd.co",

    # Utilities & Tools
    "google translate": "https://translate.google.com",
    "deepl translate": "https://deepl.com",
    "wetransfer": "https://wetransfer.com",
    "filebin": "https://filebin.net",
    "0x0": "https://0x0.st",
    "pastebin": "https://pastebin.com",
    "hastebin": "https://hastebin.com",
    "privnote": "https://privnote.com",
    "vpn": "https://protonvpn.com",
    "nordvpn": "https://nordvpn.com",
    "expressvpn": "https://expressvpn.com",
    "1.1.1.1": "https://1.1.1.1",
    "speedtest": "https://speedtest.net",
    "fast": "https://fast.com",
    "whatismyip": "https://whatismyip.com",
    "downdetector": "https://downdetector.com",
    "is it down": "https://downforeveryoneorjustme.com",
    "caniuse": "https://caniuse.com",
    "gtmetrix": "https://gtmetrix.com",
    "pagespeed": "https://pagespeed.web.dev",
    "archive": "https://web.archive.org",
    "wayback": "https://web.archive.org",
    "linktree": "https://linktr.ee",
    "bit.ly": "https://bit.ly",
    "tinyurl": "https://tinyurl.com",
    "qr code": "https://qr-code-generator.com",
    "wolfram": "https://wolframalpha.com",
    "calculator": "https://calculator.net",
    "unit converter": "https://unitconverter.net",
    "timeanddate": "https://timeanddate.com",
    "worldtimeserver": "https://worldtimeserver.com",

    # Misc Brands
    "tesla": "https://tesla.com",
    "apple": "https://apple.com",
    "microsoft": "https://microsoft.com",
    "google products": "https://about.google/products",
    "samsung": "https://samsung.com",
    "oneplus": "https://oneplus.com",
    "realme": "https://realme.com",
    "xiaomi": "https://mi.com",
    "oppo": "https://oppo.com",
    "vivo": "https://vivo.com",
    "motorola": "https://motorola.com",
    "lg": "https://lg.com",
    "sony": "https://sony.com",
    "lenovo": "https://lenovo.com",
    "dell": "https://dell.com",
    "hp": "https://hp.com",
    "asus": "https://asus.com",
    "acer": "https://acer.com",
    "msi": "https://msi.com",
    "razer": "https://razer.com",
    "corsair": "https://corsair.com",
    "logitech": "https://logitech.com",
    "intel": "https://intel.com",
    "amd": "https://amd.com",
    "nvidia": "https://nvidia.com",
}

# ─── DESKTOP APP DATABASE ────────────────────────────────────
APPS = {
    "notepad": ["notepad.exe"],
    "calculator": ["calc.exe"],
    "paint": ["mspaint.exe"],
    "task manager": ["taskmgr.exe"],
    "file manager": ["explorer.exe"],
    "explorer": ["explorer.exe"],
    "cmd": ["cmd.exe"],
    "terminal": [f"C:\\Users\\{USER}\\AppData\\Local\\Microsoft\\WindowsApps\\wt.exe", "wt.exe", "cmd.exe"],
    "powershell": ["powershell.exe"],
    "settings": ["ms-settings:"],
    "control panel": ["control.exe"],
    "vs code": [f"C:\\Users\\{USER}\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe", "code"],
    "vscode": [f"C:\\Users\\{USER}\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe", "code"],
    "chrome": [f"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe", "chrome"],
    "firefox": [f"C:\\Program Files\\Mozilla Firefox\\firefox.exe", "firefox"],
    "edge": ["msedge.exe"],
    "vlc": [f"C:\\Program Files\\VideoLAN\\VLC\\vlc.exe"],
    "spotify": [f"C:\\Users\\{USER}\\AppData\\Roaming\\Spotify\\Spotify.exe"],
    "discord": [f"C:\\Users\\{USER}\\AppData\\Local\\Discord\\app-1.0.9168\\Discord.exe"],
    "steam": [f"C:\\Program Files (x86)\\Steam\\Steam.exe"],
    "obs": [f"C:\\Program Files\\obs-studio\\bin\\64bit\\obs64.exe"],
    "photoshop": [f"C:\\Program Files\\Adobe\\Adobe Photoshop 2024\\Photoshop.exe"],
    "figma": [f"C:\\Users\\{USER}\\AppData\\Local\\Figma\\Figma.exe"],
    "word": [f"C:\\Program Files\\Microsoft Office\\root\\Office16\\WINWORD.EXE"],
    "excel": [f"C:\\Program Files\\Microsoft Office\\root\\Office16\\EXCEL.EXE"],
    "powerpoint": [f"C:\\Program Files\\Microsoft Office\\root\\Office16\\POWERPNT.EXE"],
    "zoom": [f"C:\\Users\\{USER}\\AppData\\Roaming\\Zoom\\bin\\Zoom.exe"],
    "whatsapp": [f"C:\\Users\\{USER}\\AppData\\Local\\WhatsApp\\WhatsApp.exe", "whatsapp:"],
    "telegram": [f"C:\\Users\\{USER}\\AppData\\Roaming\\Telegram Desktop\\Telegram.exe"],
    "teams": [f"C:\\Users\\{USER}\\AppData\\Local\\Microsoft\\Teams\\current\\Teams.exe"],
    "minecraft": [f"C:\\Program Files (x86)\\Minecraft Launcher\\MinecraftLauncher.exe"],
    "valorant": [f"C:\\Riot Games\\VALORANT\\live\\VALORANT.exe"],
    "epic": [f"C:\\Program Files (x86)\\Epic Games\\Launcher\\Portal\\Binaries\\Win32\\EpicGamesLauncher.exe"],
    "blender": [f"C:\\Program Files\\Blender Foundation\\Blender 4.0\\blender.exe"],
    "snipping tool": ["SnippingTool.exe"],
    "store": ["ms-windows-store:"],
    "wordpad": ["wordpad.exe"],
    "clock": ["ms-clock:"],
    "weather app": ["bingweather:"],
    "photos": ["ms-photos:"],
    "camera": ["microsoft.windows.camera:"],
}

# ─── COMMAND PROCESSOR ───────────────────────────────────────
def process_command(text: str, persona: str = "jarvis", session_id: str = "default") -> dict:
    t = text.lower().strip()

    # Time
    if re.search(r"(what.?s the time|what time|current time|time now|kitna baja)", t):
        now = datetime.datetime.now().strftime("%I:%M:%S %p")
        return {"action": "speak", "msg": f"Current time is {now}."}

    # Date
    if re.search(r"(today.?s date|what day|current date|aaj kya date)", t):
        d = datetime.datetime.now().strftime("%A, %B %d, %Y")
        return {"action": "speak", "msg": f"Today is {d}."}

    # Weather
    if re.search(r"(weather|temperature|mausam)", t):
        result = get_weather()
        return {"action": "speak", "msg": result}

    # Screenshot
    if re.search(r"(screenshot|screen shot|capture)", t):
        result = take_screenshot()
        return {"action": "speak", "msg": result}

    # Lock
    if re.search(r"(lock.*(screen|pc|computer)|screen lock)", t):
        result = lock_screen()
        return {"action": "speak", "msg": result}

    # Shutdown
    if re.search(r"(shutdown|shut down|power off)", t):
        return {"action": "confirm", "msg": "System shutdown?", "cmd": "shutdown"}

    # Restart
    if re.search(r"(restart|reboot)", t):
        return {"action": "confirm", "msg": "Restart system?", "cmd": "restart"}

    # Sleep
    if re.search(r"\bsleep\b", t):
        do_power("sleep")
        return {"action": "speak", "msg": "System going to sleep."}

    # Volume
    m = re.search(r"(?:set\s+)?volume\s+(?:to\s+)?(\d+)", t)
    if m:
        return {"action": "speak", "msg": set_vol(int(m.group(1)))}

    # Mute
    if re.search(r"\bmute\b", t):
        return {"action": "speak", "msg": set_vol(0)}

    # Battery
    if re.search(r"(battery|charge|charging)", t):
        return {"action": "speak", "msg": get_battery()}

    # IP
    if re.search(r"(my ip|ip address|mera ip)", t):
        return {"action": "speak", "msg": get_my_ip()}

    # System info
    if re.search(r"(system info|cpu|ram|memory|processor)", t):
        return {"action": "speak", "msg": get_sysinfo()}

    # Reminder/Timer
    m = re.search(r"(?:set\s+a?\s*(?:reminder|timer)|remind\s+me).+?(\d+(?:\.\d+)?)\s*(min|minute|sec|second|hour|hr)", t)
    if m:
        val = float(m.group(1))
        unit = m.group(2)
        if unit.startswith("sec"): ms = int(val * 1000)
        elif unit.startswith("h"): ms = int(val * 3600000)
        else: ms = int(val * 60000)
        label = f"Timer — {val} {unit}"
        return {"action": "reminder", "msg": f"Reminder set for {val} {unit}.", "ms": ms, "label": label}

    # Joke
    if re.search(r"(joke|funny|make me laugh|mazak)", t):
        import random
        jokes = [
            "Why do programmers prefer dark mode? Because light attracts bugs, sir.",
            "I would tell you a UDP joke, but you might not get it.",
            "A SQL query walks into a bar — sees two tables and asks: can I join you?",
            "Why did the AI cross the road? It was following the training data.",
            "Debugging is like being the detective in a crime movie where you are also the murderer.",
            "There are 10 kinds of people: those who understand binary, and those who don't.",
            "Why do Java developers wear glasses? Because they don't see sharp.",
            "A programmer's wife says: go to the store, get a gallon of milk, and if they have eggs, get 12. He came home with 12 gallons of milk.",
        ]
        return {"action": "speak", "msg": random.choice(jokes)}

    # Motivation
    if re.search(r"(motivat|inspir|quote|encourage)", t):
        import random
        quotes = [
            "The Arc Reactor was just a prototype. So are you — version one of many, sir.",
            "The only way to do great work is to love what you do.",
            "Every expert was once a beginner. Keep going.",
            "Intelligence without ambition is a bird without wings.",
            "In the armor of knowledge, you are unstoppable.",
            "Success is not final, failure is not fatal: it is the courage to continue that counts.",
            "The future belongs to those who believe in the beauty of their dreams.",
            "It always seems impossible until it's done.",
        ]
        return {"action": "speak", "msg": random.choice(quotes)}

    # YouTube search
    m = re.search(r"(?:search|play|find)\s+(.+?)\s+(?:on\s+)?(?:youtube|yt)", t)
    if m:
        q = m.group(1)
        url = f"https://youtube.com/results?search_query={urllib.parse.quote(q)}"
        return {"action": "open", "url": url, "msg": f"Searching YouTube for {q}.", "name": "YouTube"}

    # Spotify search
    m = re.search(r"(?:play|search)\s+(.+?)\s+(?:on\s+)?spotify", t)
    if m:
        q = m.group(1)
        url = f"https://open.spotify.com/search/{urllib.parse.quote(q)}"
        return {"action": "open", "url": url, "msg": f"Playing {q} on Spotify.", "name": "Spotify"}

    # Google search
    m = re.search(r"(?:search|google|find)\s+(?:for\s+)?(.+?)(?:\s+on\s+(?:google|web))?$", t)
    if m and not re.search(r"(open|launch|start)", t):
        q = m.group(1).strip()
        if q and len(q) > 2:
            url = f"https://google.com/search?q={urllib.parse.quote(q)}"
            return {"action": "open", "url": url, "msg": f"Searching Google for {q}.", "name": "Google"}

    # Open website
    m = re.search(r"(?:open|launch|go to|visit|jaao|kholo)\s+(.+)", t)
    if m:
        name = m.group(1).strip()
        name = re.sub(r"\s*(app|website|site|page)$", "", name).strip()

        # Check websites dict
        key = name.lower()
        if key in WEBSITES:
            return {"action": "open", "url": WEBSITES[key], "msg": f"Opening {name}.", "name": name}

        # Fuzzy match websites
        for k, url in WEBSITES.items():
            if key in k or k in key:
                return {"action": "open", "url": url, "msg": f"Opening {k}.", "name": k}

        # Check desktop apps
        if key in APPS:
            return {"action": "app", "app": key, "msg": f"Launching {name}."}
        for k in APPS:
            if key in k or k in key:
                return {"action": "app", "app": k, "msg": f"Launching {k}."}

        # Fallback: Google search
        url = f"https://google.com/search?q={urllib.parse.quote(name)}"
        return {"action": "open", "url": url, "msg": f"Searching for {name}.", "name": name}

    # Default: AI
    return {"action": "ai", "prompt": text, "session_id": session_id}


# ─── SYSTEM FUNCTIONS ────────────────────────────────────────
def take_screenshot():
    try:
        import pyautogui
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        desk = os.path.join(os.path.expanduser("~"), "Desktop")
        path = os.path.join(desk, f"JARVIS_{ts}.png")
        pyautogui.screenshot(path)
        return f"Screenshot saved: JARVIS_{ts}.png"
    except Exception as e:
        return f"Screenshot failed: {str(e)}"

def lock_screen():
    try:
        if OS_NAME == "Windows": subprocess.Popen("rundll32.exe user32.dll,LockWorkStation", shell=True)
        elif OS_NAME == "Darwin": subprocess.Popen(["pmset","displaysleepnow"])
        else: subprocess.Popen(["xdg-screensaver","lock"])
        return "Screen locked."
    except Exception as e:
        return f"Lock failed: {str(e)}"

def set_vol(level: int):
    try:
        if OS_NAME == "Windows":
            script = f"""
$wshell = New-Object -ComObject wscript.shell
for ($i=0; $i -lt 50; $i++) {{ $wshell.SendKeys([char]174) }}
$steps = [int]({level} / 2)
for ($i=0; $i -lt $steps; $i++) {{ $wshell.SendKeys([char]175) }}
"""
            subprocess.Popen(["powershell","-WindowStyle","Hidden","-Command",script])
        elif OS_NAME == "Darwin": subprocess.run(["osascript","-e",f"set volume output volume {level}"])
        else: subprocess.run(["amixer","-q","sset","Master",f"{level}%"])
        return f"Volume set to {level}%."
    except Exception as e:
        return f"Volume error: {str(e)}"

def do_power(action: str):
    try:
        if action == "shutdown":
            if OS_NAME == "Windows": subprocess.Popen("shutdown /s /t 5", shell=True)
        elif action == "restart":
            if OS_NAME == "Windows": subprocess.Popen("shutdown /r /t 5", shell=True)
        elif action == "sleep":
            if OS_NAME == "Windows": subprocess.Popen("rundll32.exe powrprof.dll,SetSuspendState 0,1,0", shell=True)
        return f"System will {action}."
    except Exception as e:
        return str(e)

def get_weather():
    try:
        r = urllib.request.urlopen("https://wttr.in/?format=j1", timeout=5)
        d = json.loads(r.read())
        cur = d['current_condition'][0]
        area = d['nearest_area'][0]
        city = area['areaName'][0]['value'] if area.get('areaName') else "your area"
        temp = cur['temp_C']
        desc = cur['weatherDesc'][0]['value']
        feels = cur['FeelsLikeC']
        humidity = cur['humidity']
        return f"In {city}: {temp}°C, {desc}. Feels like {feels}°C, humidity {humidity}%."
    except:
        return "Weather data unavailable right now."

def get_battery():
    try:
        import psutil
        bat = psutil.sensors_battery()
        if bat:
            status = "charging" if bat.power_plugged else "on battery"
            mins = bat.secsleft // 60 if bat.secsleft and bat.secsleft > 0 else 0
            time_str = f", {mins} minutes remaining" if mins > 0 and not bat.power_plugged else ""
            return f"Battery is at {round(bat.percent)}%, {status}{time_str}."
        return "Battery info not available."
    except:
        return "Battery monitoring not available."

def get_my_ip():
    try:
        r = urllib.request.urlopen("https://api.ipify.org?format=json", timeout=5)
        return f"Your public IP is {json.loads(r.read())['ip']}."
    except:
        import socket
        try: return f"Local IP: {socket.gethostbyname(socket.gethostname())}"
        except: return "Could not determine IP address."

def get_sysinfo():
    try:
        import psutil
        cpu = psutil.cpu_percent(interval=0.3)
        ram = psutil.virtual_memory()
        return f"CPU at {cpu:.0f}%, RAM {ram.percent:.0f}% used ({round(ram.used/1e9,1)}GB of {round(ram.total/1e9,1)}GB)."
    except:
        return "System info requires psutil installation."

def open_app(name: str):
    if name not in APPS:
        return False, f"App '{name}' not found."
    paths = APPS[name]
    for path in paths:
        try:
            if path.endswith(":"):
                os.startfile(path)
                return True, f"{name} opened!"
            elif os.path.exists(path):
                subprocess.Popen([path])
                return True, f"{name} opened!"
            else:
                subprocess.Popen(path, shell=True)
                return True, f"Opening {name}..."
        except:
            continue
    return False, f"Could not launch '{name}'."

# ─── GROQ AI ─────────────────────────────────────────────────
def ask_groq(prompt: str, persona: str = "jarvis", session_id: str = "default") -> str:
    global conversation_history

    if session_id not in conversation_history:
        conversation_history[session_id] = []

    history = conversation_history[session_id]

    messages = [{"role": "system", "content": PERSONAS[persona]["system"]}]
    messages += history[-10:]  # Last 5 exchanges for context
    messages.append({"role": "user", "content": prompt})

    try:
        response = req.post(GROQ_URL,
            headers={
                "Authorization": f"Bearer {GROQ_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 200,
                "top_p": 0.9,
                "stream": False
            },
            timeout=10
        )
        if response.status_code == 200:
            reply = response.json()["choices"][0]["message"]["content"].strip()
            history.append({"role": "user", "content": prompt})
            history.append({"role": "assistant", "content": reply})
            if len(history) > 20:
                conversation_history[session_id] = history[-20:]
            return reply
        else:
            return f"AI error: {response.status_code}"
    except Exception as e:
        return "Neural connection temporarily unavailable. Please retry."

# ─── FLASK ROUTES ────────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory(".", "index.html")

@app.route("/api/command", methods=["POST"])
def command():
    data = request.json
    text = data.get("text", "").strip()
    persona = data.get("persona", "jarvis")
    session_id = data.get("session_id", "default")

    if not text:
        return jsonify({"error": "No command"}), 400

    result = process_command(text, persona, session_id)

    if result["action"] == "ai":
        reply = ask_groq(result["prompt"], persona, session_id)
        result["msg"] = reply
        result["action"] = "speak"

    elif result["action"] == "app":
        ok, msg = open_app(result["app"])
        result["msg"] = msg
        result["action"] = "speak"

    elif result["action"] == "confirm":
        pass  # Frontend handles confirmation

    return jsonify(result)

@app.route("/api/ai", methods=["POST"])
def ai_direct():
    data = request.json
    prompt = data.get("prompt", "")
    persona = data.get("persona", "jarvis")
    session_id = data.get("session_id", "default")
    reply = ask_groq(prompt, persona, session_id)
    return jsonify({"reply": reply})

@app.route("/api/weather", methods=["GET"])
def weather():
    return jsonify({"result": get_weather()})

@app.route("/api/sysinfo", methods=["GET"])
def sysinfo():
    try:
        import psutil
        cpu = psutil.cpu_percent(interval=0.3)
        ram = psutil.virtual_memory()
        disk = psutil.disk_usage('C:\\' if OS_NAME == "Windows" else '/')
        bat = psutil.sensors_battery()
        return jsonify({
            "cpu": round(cpu, 1),
            "ram": round(ram.percent, 1),
            "disk": round(disk.percent, 1),
            "battery": round(bat.percent) if bat else None,
            "plugged": bat.power_plugged if bat else None,
            "os": OS_NAME,
            "host": platform.node()
        })
    except:
        import random
        return jsonify({
            "cpu": round(random.uniform(10, 40), 1),
            "ram": round(random.uniform(40, 75), 1),
            "disk": round(random.uniform(30, 60), 1),
            "battery": None,
            "plugged": None,
            "os": OS_NAME,
            "host": platform.node()
        })

@app.route("/api/websites", methods=["GET"])
def websites():
    return jsonify({"count": len(WEBSITES), "sites": list(WEBSITES.keys())})

@app.route("/api/personas", methods=["GET"])
def personas():
    return jsonify({k: {"name": v["name"], "greet": v["greet"][0]} for k, v in PERSONAS.items()})

@app.route("/api/power", methods=["POST"])
def power():
    data = request.json
    cmd = data.get("cmd", "")
    result = do_power(cmd)
    return jsonify({"result": result})

@app.route("/api/clear_history", methods=["POST"])
def clear_history():
    data = request.json
    session_id = data.get("session_id", "default")
    conversation_history.pop(session_id, None)
    return jsonify({"status": "cleared"})

# ─── ENTRY POINT ─────────────────────────────────────────────
if __name__ == "__main__":
    print("\n" + "═" * 55)
    print("  🤖 J.A.R.V.I.S v10.0 SUPREME — Starting...")
    print("  📡 Backend: http://localhost:5000")
    print("  🧠 AI: Llama-3.3-70B via Groq (Ultra Fast)")
    print(f"  🌐 Websites: {len(WEBSITES)}+ loaded")
    print(f"  💻 OS: {OS_NAME}")
    print("═" * 55 + "\n")

    # Auto-open browser
    threading.Timer(1.5, lambda: webbrowser.open("http://localhost:5000")).start()
    app.run(host="0.0.0.0", port=5000, debug=False, threaded=True)
