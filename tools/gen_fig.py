"""A painted figurine from a picture, through fal.ai (TRELLIS: shape and colours in one pass).
Usage: python tools/gen_fig.py <name> [model]   reads web/art/fig_<name>.jpg, writes web/art/fig/<name>_peint.glb
"""
import base64, json, sys, time, urllib.request
from pathlib import Path

from gen_art import cred

ART = Path(__file__).resolve().parent.parent / "web" / "art"


def generate(name, model="fal-ai/trellis"):
    picture = "data:image/jpeg;base64," + base64.b64encode((ART / f"fig_{name}.jpg").read_bytes()).decode()
    body = {"image_url": picture, "texture_size": 1024, "mesh_simplify": 0.95}
    req = urllib.request.Request(f"https://fal.run/{model}", data=json.dumps(body).encode(),
                                 headers={"Authorization": f"Key {cred('FAL_KEY')}", "Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=600) as r:
        res = json.load(r)
    mesh = res.get("model_mesh") or res.get("model_glb")
    data = urllib.request.urlopen(mesh["url"], timeout=300).read()
    out = ART / "fig" / f"{name}_peint.glb"
    out.write_bytes(data)
    print(f"{out.name} {len(data) // 1024} Ko in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    generate(*sys.argv[1:3])
