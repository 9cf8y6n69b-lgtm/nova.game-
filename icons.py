"""أيقونات البوت البيضاء: الرمز [[name]] يتحول لإيموجي مخصص قبل ما ترسل الرسالة"""
import os
import re
import traceback

import discord

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images", "emojis")
FALLBACK = {'plus': '+', 'minus': '-', 'rank1': '1.', 'rank2': '2.', 'rank3': '3.', 'vs': 'VS', 'warn': '!', 'x': 'X', 'o': 'O', 'check': '✓', 'tick': '✓', 'dot_empty': '·', 'disc': '●', 'ring': '○', 'n1': '1', 'n2': '2', 'n3': '3', 'n4': '4', 'n5': '5', 'n6': '6', 'n7': '7', 'question': '?', 'times': '×'}
IDS = {}  # name -> "<:tl_name:id>"
TOKEN = re.compile(r"\[\[(\w+)\]\]")
RICH = {"content", "description", "title", "value", "name"}  # أماكن تعرض الإيموجي المخصص


def fill(text):
    return TOKEN.sub(lambda m: IDS.get(m[1]) or FALLBACK.get(m[1], ""), text)


def plain(text):
    return TOKEN.sub("", text).strip()


def reaction(name):
    return IDS.get(name) or "\u2714"


def part(name):
    e = discord.PartialEmoji.from_str(IDS[name])
    return {"name": e.name, "id": str(e.id)}


def walk(o, rich=True):
    if isinstance(o, list):
        return [walk(x, rich) for x in o]
    if not isinstance(o, dict):
        return o
    o = dict(o)
    comp = o.get("type") == 2 or ("label" in o and "value" in o)  # زر أو خيار قائمة
    emo = o.get("emoji")
    if isinstance(emo, dict) and TOKEN.fullmatch(emo.get("name") or ""):
        n = TOKEN.fullmatch(emo["name"])[1]
        if n in IDS:
            o["emoji"] = part(n)
        else:
            del o["emoji"]
    if comp and isinstance(o.get("label"), str):
        found = TOKEN.findall(o["label"])
        label = plain(o["label"])
        if found and "emoji" not in o and found[0] in IDS:
            o["emoji"] = part(found[0])
        if not label and "emoji" not in o:
            label = FALLBACK.get(found[0]) if found else None
            label = label or "-"
        o["label"] = label
    for k, v in o.items():
        if isinstance(v, (dict, list)):
            o[k] = walk(v, rich and k not in ("activities", "options"))
        elif isinstance(v, str) and not (comp and k in ("label", "value")):
            if k in RICH and rich:
                o[k] = fill(v)
            elif k in ("name", "label", "placeholder", "description", "state", "title"):
                o[k] = plain(v)
    return o


_to_json = discord.utils._to_json
discord.utils._to_json = lambda obj: _to_json(walk(obj))


async def load(bot):
    """يرفع الأيقونات على تطبيق البوت مرة وحدة"""
    try:
        have = {e.name: e for e in await bot.fetch_application_emojis()}
    except Exception:
        traceback.print_exc()
        return
    for file in sorted(os.listdir(DIR)):
        name = file[:-4]
        try:
            e = have.get("tl_" + name)
            if e is None:
                with open(os.path.join(DIR, file), "rb") as f:
                    e = await bot.create_application_emoji(name="tl_" + name, image=f.read())
            IDS[name] = str(e)
        except Exception:
            traceback.print_exc()
