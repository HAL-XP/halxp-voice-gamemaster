"""Generate map and token art with fal.ai (FLUX). Usage: python tools/gen_art.py <name> <width> <height> "<prompt>" """
import json, os, re, sys, time, urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "web" / "art"

def cred(name):
    places = [Path(__file__).resolve().parent.parent / ".credentials",]
    if name.startswith("FAL_"):          # the fal key is this project's own, never the PC-wide one (Alex, 9 Dec 2026)
        places = places[:1]
    for path in places:
        if path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                m = re.match(rf"\s*(?:export\s+)?{name}=[\"']?([^\"'\s]+)", line)
                if m: return m.group(1)

def generate(name, w, h, prompt, model="fal-ai/flux/dev"):
    body = {"prompt": prompt, "image_size": {"width": w, "height": h}, "num_images": 1, "enable_safety_checker": True}
    req = urllib.request.Request(f"https://fal.run/{model}", data=json.dumps(body).encode(),
                                 headers={"Authorization": f"Key {cred('FAL_KEY')}", "Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=180) as r:
        res = json.load(r)
    url = res["images"][0]["url"]
    ext = ".png" if ".png" in url else ".jpg"
    data = urllib.request.urlopen(url, timeout=120).read()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}{ext}").write_bytes(data)
    (OUT / f"{name}.prompt.txt").write_text(f"{model}\n{prompt}\n", encoding="utf-8")
    print(f"{name}{ext} {len(data)//1024} Ko in {time.time()-t0:.0f}s", flush=True)

if __name__ == "__main__":
    generate(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], *(sys.argv[5:6]))
