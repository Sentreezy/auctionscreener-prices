"""Builds prices.json.gz: TCGplayer's public Pokemon prices (English and Japanese) from TCGCSV
(tcgcsv.com, a daily copy published for programs to read), trimmed to what AuctionScreener needs.
Runs once a day on GitHub Actions. No keys or accounts are used."""
import gzip, json, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

TCGCSV = "https://tcgcsv.com/tcgplayer"
CATEGORIES = {"en": 3, "ja": 85}
UA = "AuctionScreener-prices/1.0 (daily public price index)"
KEEP_EXT = re.compile(r"^(Number|HP|Attack|Ability)", re.I)


def get(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            if i == tries - 1:
                raise
            time.sleep(2 + 3 * i)


def group(cat, g):
    gid = g["groupId"]
    prods = get(f"{TCGCSV}/{cat}/{gid}/products").get("results") or []
    prices = get(f"{TCGCSV}/{cat}/{gid}/prices").get("results") or []
    p_out = []
    for p in prods:
        ext = [{"name": e.get("name"), "value": e.get("value")} for e in (p.get("extendedData") or [])
               if KEEP_EXT.match(e.get("name") or "")]
        p_out.append({"productId": p.get("productId"), "name": p.get("name"), "cleanName": p.get("cleanName"),
                      "imageUrl": p.get("imageUrl"), "url": p.get("url"), "extendedData": ext})
    q_out = [{"productId": q.get("productId"), "subTypeName": q.get("subTypeName"),
              "marketPrice": q.get("marketPrice"), "lowPrice": q.get("lowPrice"),
              "highPrice": q.get("highPrice")} for q in prices]
    return {"groupId": gid, "name": g.get("name"), "publishedOn": g.get("publishedOn"),
            "products": p_out, "prices": q_out}


def main(out="prices.json.gz"):
    data = {"made": int(time.time()), "source": "tcgcsv.com (TCGplayer market prices)", "langs": {}}
    for lang, cat in CATEGORIES.items():
        groups = get(f"{TCGCSV}/{cat}/groups").get("results") or []
        with ThreadPoolExecutor(4) as ex:
            res = list(ex.map(lambda g: _safe(cat, g), groups))
        data["langs"][lang] = [r for r in res if r]
        print(lang, len(groups), "groups,", sum(len(r["products"]) for r in data["langs"][lang]), "products")
    with gzip.open(out, "wt", encoding="utf-8") as f:
        json.dump(data, f, separators=(",", ":"))


def _safe(cat, g):
    try:
        return group(cat, g)
    except Exception as e:
        print("skipped", g.get("name"), e, file=sys.stderr)
        return None


if __name__ == "__main__":
    main(*sys.argv[1:])
