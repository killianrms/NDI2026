"""Telecharge les textures Poly Haven (CC0) dans musee/assets/<nom>/. Rejouable."""
import json
import os
import urllib.request

UA = {"User-Agent": "museum-asset-fetcher/1.0"}
ASSETS = ["concrete_floor_02", "plastered_wall_04", "dark_rock", "rock_boulder_dry", "fine_grained_wood"]
MAPS = {"diff": ("Diffuse",), "rough": ("Rough",), "nor": ("nor_gl",), "disp": ("Displacement",)}
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return r.read()


def main():
    for name in ASSETS:
        folder = os.path.join(ROOT, name)
        os.makedirs(folder, exist_ok=True)
        files = json.loads(get(f"https://api.polyhaven.com/files/{name}"))
        for short, keys in MAPS.items():
            dest = os.path.join(folder, f"{short}.jpg")
            if os.path.exists(dest) and os.path.getsize(dest) > 0:
                continue
            if keys[0] not in files:
                continue
            url = files[keys[0]]["2k"]["jpg"]["url"]
            if not url.startswith("https://dl.polyhaven.org/"):
                raise SystemExit("URL inattendue : " + url)
            data = get(url)
            with open(dest, "wb") as fh:
                fh.write(data)
            print(name, short, len(data))


main()
