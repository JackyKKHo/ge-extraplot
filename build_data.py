"""Build data.js for GE Extraplot: daily GE price history (2-day stride) + base64 icons."""
import json, time, base64, urllib.request, urllib.parse, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "ge-extraplot-game/1.0 (personal hobby project)"}

NAMES = """Abyssal whip|Twisted bow|Scythe of vitur (uncharged)|Tumeken's shadow (uncharged)|Elysian spirit shield|Spectral spirit shield|Arcane spirit shield|
Dragon claws|Armadyl godsword|Bandos godsword|Saradomin godsword|Zamorak godsword|Bandos chestplate|Bandos tassets|Armadyl chestplate|Armadyl chainskirt|Armadyl helmet|
Primordial crystal|Pegasian crystal|Eternal crystal|Toxic blowpipe (empty)|Trident of the swamp (e)|Abyssal dagger|Abyssal bludgeon|Kraken tentacle|
Dragon warhammer|Dragon hunter crossbow|Dragon hunter lance|Ghrazi rapier|Sanguinesti staff (uncharged)|Justiciar faceguard|Avernic defender hilt|
Kodai insignia|Ancestral robe top|Ancestral robe bottom|Ancestral hat|Dexterous prayer scroll|Arcane prayer scroll|Dinh's bulwark|Elder maul|Twisted buckler|
Zaryte crossbow|Torva full helm (damaged)|Nihil horn|Ancient hilt|Zaryte vambraces|Masori mask|Osmumten's fang|Lightbearer|Elidinis' ward|
Inquisitor's great helm|Inquisitor's hauberk|Inquisitor's mace|Nightmare staff|Harmonised orb|Volatile orb|Eldritch orb|
Voidwaker hilt|Ancient godsword|Zenyte shard|Amulet of torture|Necklace of anguish|Tormented bracelet|Ring of suffering|Onyx|
Berserker ring|Archers ring|Seers ring|Warrior ring|Dragon boots|Ranger boots|Infinity boots|Occult necklace|Imbued heart|Dragon pickaxe|Dragon axe|
Saradomin's light|Bandos boots|Black mask|Granite maul|Dark bow|Dragon defender ornament kit|Heavy ballista|Light ballista|
Twisted ancestral colour kit|Third age pickaxe|3rd age platebody|3rd age longsword|Ranger's tunic|
Blue partyhat|Red partyhat|White partyhat|Christmas cracker|Santa hat|Red halloween mask|
Old school bond|Cannonball|Zulrah's scales|Dragon bones|Superior dragon bones|Dragon dart tip|Rune arrow|Amethyst arrow|Dragon arrow|
Blood rune|Death rune|Soul rune|Wrath rune|Nature rune|Law rune|Chaos rune|Astral rune|Pure essence|
Anglerfish|Shark|Manta ray|Dark crab|Karambwan|Raw shark|Raw anglerfish|
Prayer potion(4)|Super restore(4)|Saradomin brew(4)|Super combat potion(4)|Ranging potion(4)|Stamina potion(4)|Divine super combat potion(4)|
Ranarr weed|Snapdragon|Torstol|Toadflax|Grimy ranarr weed|Ranarr seed|Snapdragon seed|Torstol seed|Magic seed|Yew seed|Palm tree seed|
Magic logs|Yew logs|Redwood logs|Teak plank|Mahogany plank|Oak plank|
Runite ore|Adamantite ore|Coal|Iron ore|Gold ore|Runite bar|Adamantite bar|Gold bar|Steel bar|Amethyst|
Flax|Bow string|Cowhide|Green dragonhide|Black dragonhide|Blue dragonhide|Red dragonhide|
Battlestaff|Air battlestaff|Uncut diamond|Uncut dragonstone|Uncut ruby|Dragonstone|
Mithril grapple|Chinchompa|Red chinchompa|Black chinchompa|
Ancient shard|Crystal shard|Bird nest|Molten glass|Bucket of sand|Soda ash|Seaweed|Giant seaweed|
Lobster|Swordfish|Raw lobster|Monkfish|Wine of zamorak|Eye of newt|Limpwurt root|White berries|Snape grass|Mort myre fungus|
Ferocious gloves|Hydra leather|Brimstone ring|Dragon knife|Morrigan's javelin|Vesta's longsword|Statius's warhammer|Zuriel's staff|
Crystal armour seed|Enhanced crystal weapon seed|Crystal weapon seed|Tanzanite fang|Magic fang|Serpentine visage|Uncut onyx|
Trident of the seas (full)|Saradomin sword|Zamorakian spear|Staff of the dead|Armadyl crossbow|Rune platebody|Rune scimitar|Dragon scimitar|
Abyssal tentacle|Amulet of fury|Amulet of glory(6)|Fighter torso|Fire cape|Dragon platebody|Dragonfire shield|Draconic visage|Skeletal visage|
Bludgeon spine|Bludgeon claw|Bludgeon axon|Hydra's claw|Hydra tail|Ring of the gods|Treasonous ring|Tyrannical ring|Dragon chainbody|
Smouldering stone|Dragon full helm|Ancient wyvern shield|Craw's bow (u)|Viggora's chainmace (u)|Thammaron's sceptre (u)|Dragon pickaxe (or)|
Infernal axe (uncharged)|Infernal pickaxe (uncharged)|Ring of endurance (uncharged)|Venator shard|Burning claws|Soulreaper axe|Tonalztics of ralos (uncharged)|
Sunfire fanatic cuirass|Blessed dragonhide chaps|Ancient blessing|Holy blessing|Super antifire potion(4)|Extended super antifire(4)|Anti-venom+(4)|
Saturated heart|Purging staff|Echo crystal|Masori body|Masori chaps|Bow of faerdhinen (inactive)|Blade of saeldor (inactive)|Crystal armour seed"""
names = [n.strip() for n in NAMES.replace("\n", "").split("|") if n.strip()]
names = list(dict.fromkeys(names))

try:
    _req = urllib.request.Request("https://prices.runescape.wiki/api/v1/osrs/mapping", headers=UA)
    with urllib.request.urlopen(_req, timeout=30) as _r:
        open(os.path.join(HERE, "mapping.json"), "wb").write(_r.read())
except Exception as e:
    print("mapping refresh failed, using cached:", e)
mapping = json.load(open(os.path.join(HERE, "mapping.json"), encoding="utf-8"))
by_name = {m["name"].lower(): m for m in mapping}

def _get_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

# Add the most-traded items (by gp value and by quantity) from the last 24h.
try:
    by_id = {m["id"]: m for m in mapping}
    vol = _get_json("https://prices.runescape.wiki/api/v1/osrs/24h")["data"]
    rows = []
    for k, v in vol.items():
        m = by_id.get(int(k))
        if not m: continue
        p = v.get("avgHighPrice") or v.get("avgLowPrice") or 0
        q = (v.get("highPriceVolume") or 0) + (v.get("lowPriceVolume") or 0)
        rows.append((p * q, q if p >= 50 else 0, m["name"]))
    top_value = [r[2] for r in sorted(rows, reverse=True)[:200]]
    top_qty = [r[2] for r in sorted(rows, key=lambda r: -r[1])[:100]]
    names = list(dict.fromkeys(names + top_value + top_qty))
    print("candidate items:", len(names))
except Exception as e:
    print("volume list failed, using curated list only:", e)

def get(url, binary=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    return data if binary else json.loads(data)

DAY = 86400000
items = []
missing = []
seen_ids = set()
for n in names:
    m = by_name.get(n.lower())
    if not m:
        missing.append(n); continue
    if m["id"] in seen_ids: continue
    seen_ids.add(m["id"])
    try:
        hist = get(f"https://api.weirdgloop.org/exchange/history/osrs/all?id={m['id']}")[str(m["id"])]
    except Exception as e:
        print("fail", n, e); continue
    pts = {}
    for h in hist:
        if h["price"]:
            pts[h["timestamp"] // DAY] = h["price"]
    if len(pts) < 400:
        print("short", n, len(pts)); continue
    d0, d1 = min(pts), max(pts)
    # 2-day stride, forward-fill gaps
    arr, last = [], None
    for d in range(d0, d1 + 1, 2):
        v = pts.get(d) or pts.get(d + 1) or last
        arr.append(v); last = v
    # Trim placeholder prices from before the item really traded (long flat lead-in).
    lead = 0
    while lead + 1 < len(arr) and arr[lead + 1] == arr[0]:
        lead += 1
    if lead >= 5:
        arr = arr[lead:]
        d0 += lead * 2
    if len(arr) < 300:
        print("short after trim", n); continue
    icon = None
    try:
        fn = urllib.parse.quote(m["icon"].replace(" ", "_"))
        raw = get(f"https://oldschool.runescape.wiki/images/{fn}", binary=True)
        icon = "data:image/png;base64," + base64.b64encode(raw).decode()
    except Exception as e:
        print("icon fail", n, e)
    items.append({"id": m["id"], "n": m["name"], "m": int(m["members"]), "lim": m.get("limit"),
                  "ex": m.get("examine", ""), "d0": d0, "p": arr, "i": icon})

    time.sleep(0.25)

print("missing:", missing)
with open(os.path.join(HERE, "data.js"), "w", encoding="utf-8") as f:
    f.write("window.GE_DATA=" + json.dumps({"built": int(time.time()*1000), "items": items}, separators=(",", ":")) + ";\n")
print("items:", len(items), "bytes:", os.path.getsize(os.path.join(HERE, "data.js")))
