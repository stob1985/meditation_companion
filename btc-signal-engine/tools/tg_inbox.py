#!/usr/bin/env python3
"""Kétirányú Telegram (dec. 21.): a felhasználó a botnak ír → ez a munkamenet elvégzi az ellenőrzést → válasz Telegramon.

  python3 tools/tg_inbox.py --loop        # long-poll; minden ÚJ üzenet egy sor a stdout-on (Monitor-eseménynek)
  python3 tools/tg_inbox.py --once        # egyszeri lekérés (a függő üzenetek kiírása)
  python3 tools/tg_inbox.py --send FÁJL   # a fájl tartalmát elküldi (4000 karakteres darabokban)
  python3 tools/tg_inbox.py --send-text "szöveg"

Biztonság: a token és a chat-ID csak környezeti változóból jön (TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID), soha nem
íródik ki. Csak a TELEGRAM_CHAT_ID-ről érkező üzenetet adja tovább; a többit eldobja.
Az offset a data/tg_offset.txt-ben van (nem titok), így egy üzenet csak egyszer jön.
"""
import os, sys, time, json
import requests

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OFF = os.path.join(HERE, "data", "tg_offset.txt")
MEDIA = os.environ.get("TG_MEDIA_DIR", os.path.join(HERE, "data", "tg_media"))   # gitignore-olt
TOK = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CID = os.environ.get("TELEGRAM_CHAT_ID", "")
API = f"https://api.telegram.org/bot{TOK}"


def _off():
    try:
        return int(open(OFF).read().strip())
    except Exception:
        return 0


NEV = {"sticker": "matrica", "voice": "hangüzenet", "video_note": "videóüzenet", "animation": "GIF", "video": "videó", "audio": "hangfájl", "document": "fájl"}


def kind(m):
    """Nem szöveges üzenet típusa (2027. jan. 2.: korábban csak „nem szöveges üzenet” látszott, a tartalom elveszett)."""
    for k, n in NEV.items():
        if m.get(k):
            return f"[{n}{' ' + m[k]['emoji'] if m[k].get('emoji') else ''}]"
    return "[nem szöveges üzenet]"


def poll(timeout=25):
    try:
        r = requests.get(f"{API}/getUpdates", params={"offset": _off() + 1, "timeout": timeout}, timeout=timeout + 10).json()
    except Exception as e:
        print(f"[tg_inbox] lekérési hiba: {type(e).__name__}", file=sys.stderr, flush=True)
        time.sleep(5)
        return []
    out = []
    for u in r.get("result", []):
        open(OFF, "w").write(str(u["update_id"]))
        m = u.get("message") or u.get("edited_message") or {}
        if str(m.get("chat", {}).get("id")) != str(CID):
            continue                                  # idegen chat → eldobjuk
        txt = m.get("text") or m.get("caption") or ("[kép]" if m.get("photo") else kind(m))
        if m.get("photo") or (m.get("document") or {}).get("mime_type", "").startswith("image/"):
            fid = m["photo"][-1]["file_id"] if m.get("photo") else m["document"]["file_id"]
            try:   # a képet letöltjük, hogy a munkamenet megnézhesse (az URL-ben a token van → nem írjuk ki)
                fp = requests.get(f"{API}/getFile", params={"file_id": fid}, timeout=20).json()["result"]["file_path"]
                os.makedirs(MEDIA, exist_ok=True)
                dst = os.path.join(MEDIA, f"tg_{u['update_id']}{os.path.splitext(fp)[1] or '.jpg'}")
                open(dst, "wb").write(requests.get(f"https://api.telegram.org/file/bot{TOK}/{fp}", timeout=60).content)
                txt += f" [KÉP mentve: {dst}]"
            except Exception as e:
                txt += f" [kép letöltési hiba: {type(e).__name__}]"
        t = time.strftime("%m-%d %H:%M", time.gmtime(m.get("date", time.time()) + 3600))
        out.append(f"TELEGRAM ÜZENET ({t} HU): {txt}")
    return out


def send(text):
    if not TOK or not CID:
        return "telegram: nincs beállítva"
    res = []
    for i in range(0, len(text), 4000):
        r = requests.post(f"{API}/sendMessage", timeout=20, data={"chat_id": CID, "text": text[i:i + 4000]})
        res.append(r.status_code)
    return f"telegram {res}"


if __name__ == "__main__":
    if not TOK or not CID:
        sys.exit("TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID nincs beállítva")
    a = sys.argv[1:]
    if a[:1] == ["--send"]:
        print(send(open(a[1]).read()))
    elif a[:1] == ["--send-text"]:
        print(send(" ".join(a[1:])))
    elif a[:1] == ["--once"]:
        for l in poll(0):
            print(l)
    else:
        while True:
            for l in poll(25):
                print(l.replace("\n", " ⏎ "), flush=True)
                try:   # dec. 23.: azonnali visszaigazolás a botból (a munkamenet késve is ébredhet: 06:15 -> 06:42)
                    send("✔ Megkaptam. A válasz általában pár perc, de akár fél óra is lehet.")
                except Exception as e:
                    print(f"[tg_inbox] visszaigazolási hiba: {type(e).__name__}", file=sys.stderr, flush=True)
