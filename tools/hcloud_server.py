"""The family table's rented server on Hetzner Cloud (docs/plan_cloud.html, step 5), through its API.
The token is HCLOUD_TOKEN in the repo's .credentials (Alex's account; never printed).

  python tools/hcloud_server.py              what would be bought: the size, its monthly price, where it can be ordered (reads only)
  python tools/hcloud_server.py --create     buys it (after Alex's yes): our SSH key, then the server; prints its address
  python tools/hcloud_server.py --status     the server, if it exists

The SSH key is ~/.ssh/dnd_cloud (made here once, never in the repo)."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server.accounts import secret  # noqa: E402

API = "https://api.hetzner.cloud/v1"
NAME = "dnd-table"
SIZES = ["cx33", "cx23", "cpx31"]          # in order of preference: 4 cores 8 GB, then 2 cores 4 GB, then AMD 4 cores 8 GB
PLACES = ["nbg1", "fsn1", "hel1"]          # Germany, then Finland
KEY = Path.home() / ".ssh" / "dnd_cloud"


def api(method: str, path: str, **kw) -> dict:
    token = secret("HCLOUD_TOKEN")
    if not token:
        sys.exit("HCLOUD_TOKEN absent de .credentials")
    r = httpx.request(method, API + path, headers={"Authorization": f"Bearer {token}"}, timeout=60, **kw)
    if r.status_code >= 400:
        sys.exit(f"Hetzner {r.status_code}: {r.text[:300]}")
    return r.json() if r.content else {}


def choice(sizes=SIZES) -> tuple[dict, str, str] | None:
    """The first size we prefer that can be ordered somewhere we prefer: (type, location, monthly price with VAT)."""
    types = {t["name"]: t for t in api("GET", "/server_types", params={"per_page": 50})["server_types"]}
    for size in sizes:
        t = types.get(size)
        if not t or t.get("deprecation"):
            continue
        for place in PLACES:          # each type says where it can be ordered (the /datacenters list was removed in June 2026)
            ok = any(loc["name"] == place and loc.get("available") for loc in t.get("locations", []))
            price = next((p["price_monthly"]["gross"] for p in t["prices"] if p["location"] == place), None)
            if ok and price:
                return t, place, f"{float(price):.2f} €"
    return None


def ssh_key() -> str:
    if not KEY.exists():
        KEY.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "dnd-table", "-f", str(KEY)], check=True)
    return KEY.with_suffix(".pub").read_text().strip()


def server() -> dict | None:
    got = api("GET", "/servers", params={"name": NAME})["servers"]
    return got[0] if got else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--create", action="store_true")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--type", help="a size other than the usual ones, e.g. cax11 (ARM, if the CX are out of stock)")
    a = ap.parse_args()
    have = server()
    if a.status or have:
        if have:
            print(json.dumps({"name": have["name"], "status": have["status"], "ip": have["public_net"]["ipv4"]["ip"],
                              "type": have["server_type"]["name"], "where": have["datacenter"]["location"]["city"]}, ensure_ascii=False))
        else:
            print("aucun serveur")
        return
    pick = choice([a.type] if a.type else SIZES)
    if not pick:
        free = [f"{t['name']} ({t['cores']} cœurs, {t['memory']:g} Go) à {loc['name']}" for t in api("GET", "/server_types", params={"per_page": 50})["server_types"]
                for loc in t.get("locations", []) if loc.get("available") and loc["name"] in PLACES and not t.get("deprecation")]
        sys.exit("aucune des tailles voulues n'est disponible en Allemagne ou en Finlande ; disponibles : " + "; ".join(free))
    t, place, price = pick
    print(f"{t['name']} : {t['cores']} cœurs, {t['memory']:g} Go, {t['disk']} Go, à {place}, {price} par mois TTC (IPv4 comprise ou non : voir la console)")
    if not a.create:
        return
    pub = ssh_key()
    keys = [k for k in api("GET", "/ssh_keys")["ssh_keys"] if k["public_key"].split()[:2] == pub.split()[:2]]
    key_id = keys[0]["id"] if keys else api("POST", "/ssh_keys", json={"name": "dnd-table", "public_key": pub})["ssh_key"]["id"]
    made = api("POST", "/servers", json={"name": NAME, "server_type": t["name"], "image": "ubuntu-24.04", "location": place, "ssh_keys": [key_id],
                                         "public_net": {"enable_ipv4": True, "enable_ipv6": True}, "labels": {"projet": "dnd"}})
    ip = made["server"]["public_net"]["ipv4"]["ip"]
    print(json.dumps({"ip": ip, "address": f"{ip.replace('.', '-')}.sslip.io", "ssh": f"ssh -i {KEY} root@{ip}"}))


if __name__ == "__main__":
    main()
