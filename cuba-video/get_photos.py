"""Photos from Wikimedia Commons -> assets/src/. One licence request for all, then one download at a time; waits as long as the site asks."""
import json, os, time, urllib.parse as u, urllib.request as r, urllib.error as e
F = dict(yard1="Photograph of the La Habana Naval Shipyard.jpg", yard2="Photograph of the La Habana Naval Shipyard 2.jpg",
  drone1="Alleged Cuban military sea drone 2026.jpg", drone2="Alleged orange Cuban military drone 2026.jpg", drone3="Alleged Cuban military sea drone 2026 - 2.jpg", drone4="Alleged Cuban military drone 2026.jpg",
  capitol="El capitolio no power (balanced brightness).png", port="Havana Port (40389777970).jpg", night="Habana Vieja de noche.jpg", nasa="La Habana Nasa.jpg",
  maduro="Николас Мадуро (11-01-2025) (cropped).jpg", maduro_dea="Nicolás Maduro being escorted by the DEA.jpg", canel="Miguel Diaz-Canel on July 7, 2025 (cropped).jpg", canel22="Miguel Díaz-Canel 2022-11-22 (cropped).jpg",
  f35="U.S. Military aircraft return following actions in Venezuela.jpg", trump="P20260103MR-0139 President Donald Trump, CIA Director John Ratcliffe and Secretary of State Marco Rubio monitor U.S. military operations in Venezuela.jpg",
  trump2="P20260103MR-1127 President Donald Trump and Secretary of State Marco Rubio monitor U.S. military operations in Venezuela.jpg", trumpoff="Official Presidential Portrait of President Donald J. Trump (2025).jpg",
  dark="Second Nationwide Blackout in Cuba in a Week (CIRA 2026-03-22 - nolabels).gif", dark1="Nation-wide Power Blackout in Cuba (CIRA 2024-12-04 - after0).png", dark0="Nation-wide Power Blackout in Cuba (CIRA 2024-12-04 - before0).png",
  embassy="U.S. Flag Flaps Outside U.S. Embassy in Havana, Cuba (25998479275).jpg", embassy2="US Embassy in Havana, Cuba.jpg", f35air="F-35A Lightning II flies above the Mojave Desert.jpg",
  hospital="Hospital Calixto García de La Habana.jpg", hospital2="Hospital Municipal de La Habana.jpg",
  refinery="Oil-refinery-cuba-1.jpg", tanks="CUPET crude oil tanks near Havana, Cuba.jpg",
  flags="Cuban flags at Manhattan protest against US strikes on Cuba 2026.jpg")
def get(x, tries=12):
    for _ in range(tries):
        try: return r.urlopen(r.Request(x, headers={"User-Agent": "research-script/1.0"}), timeout=60).read()
        except e.HTTPError as z:
            if z.code != 429: print("  HTTP", z.code, x[:110]); return None
            print("  wait", z.headers.get("retry-after"), x[-60:], flush=True); time.sleep(int(z.headers.get("retry-after") or 60) + 2)
os.makedirs("assets/src", exist_ok=True)
have = json.load(open("photos.json")) if os.path.exists("photos.json") else {}
new = {k: v for k, v in F.items() if k not in have}
if new:
    d = get("https://commons.wikimedia.org/w/api.php?" + u.urlencode(dict(action="query", format="json", titles="|".join("File:" + v for v in new.values()), prop="imageinfo", iiprop="size|url|extmetadata", iiurlwidth=1920, iiextmetadatafilter="LicenseShortName|Artist|DateTimeOriginal|Credit")))
    if d:
        q = json.loads(d)["query"]; P = {p["title"][5:]: p for p in q["pages"].values()}; norm = {n["from"][5:]: n["to"][5:] for n in q.get("normalized", [])}
        have.update({k: P[norm.get(v, v)] for k, v in new.items()}); json.dump(have, open("photos.json", "w"), indent=1, ensure_ascii=False)
for k, p in json.load(open("photos.json")).items():
    if "imageinfo" not in p: print(k, "MISSING"); continue
    i = p["imageinfo"][0]; m = i["extmetadata"]; x = i["url"] if i["width"] <= 2560 or i["url"].endswith("gif") else i["thumburl"].replace("/2560px-", "/1920px-")
    f = f"assets/src/{k}." + ("gif" if i["url"].endswith("gif") else "png" if i["url"].endswith("png") else "jpg")
    if not os.path.exists(f):
        b = get(x); time.sleep(6)
        if b: open(f, "wb").write(b)
    print(k, i["width"], i["height"], m.get("LicenseShortName", {}).get("value"), os.path.exists(f), flush=True)
