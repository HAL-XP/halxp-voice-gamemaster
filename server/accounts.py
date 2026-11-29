"""Accounts: sign-in with Google, sessions, and who belongs to which table.

On when the server is started with DND_ACCOUNTS=on (which only makes sense with DND_TABLES=multi). Off, nothing here
is used and the server asks nobody who they are, as before.

Sign-in is OpenID Connect, authorization code with PKCE. No password is ever kept here: Google says who the person is,
the server keeps an account (Google's stable id, e-mail, shown name) and hands the browser a session cookie that scripts
cannot read. Everything is in the same SQLite file as the list of tables.

The identity token is read without checking its signature: it comes straight from Google's token endpoint over TLS,
in answer to this server's own request, which is the case where the OpenID Connect rules allow it (Core, 3.1.3.7).
Its issuer, audience, expiry and nonce are checked.
"""
import base64
import hashlib
import json
import os
import secrets
import sqlite3
import time
import urllib.parse
from pathlib import Path

import httpx

ON = os.environ.get("DND_ACCOUNTS") == "on"
ROOT = Path(__file__).resolve().parent.parent
AUTH_URL = os.environ.get("DND_OIDC_AUTH_URL") or "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = os.environ.get("DND_OIDC_TOKEN_URL") or "https://oauth2.googleapis.com/token"
ISSUERS = tuple(filter(None, [os.environ.get("DND_OIDC_ISSUER")])) or ("https://accounts.google.com", "accounts.google.com")
COOKIE = "dnd_session"
SCREEN_COOKIE = "dnd_ecran"          # the shared screen of a table: paired by a short code, it has no account
SCREEN_DAYS = 180
CODE_SECONDS = 600
RANK = {"spectateur": 1, "joueur": 2, "maitre": 3}
SESSION_DAYS = 30
PENDING_SECONDS = 600
ROLES = ("maitre", "joueur", "spectateur")          # in a table; "super_admin" is an account's own role, above them all


def secret(name: str) -> str:
    """A setting of this server: the environment first (tests), then the repo's .credentials (never committed, never printed)."""
    if os.environ.get(name):
        return os.environ[name]
    path = ROOT / ".credentials"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith(name + "="):
                return line.split("=", 1)[1].strip()
    return ""


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


class Accounts:
    def __init__(self, home: Path):
        self.home = home
        self.pending: dict[str, dict] = {}          # sign-ins in progress, by state: {verifier, nonce, next, at}
        self.codes: dict[str, dict] = {}            # screen codes waiting to be typed on a screen: {table, at}
        self.tries: dict[str, list[float]] = {}     # wrong screen codes, by address: a code has six digits, guessing must be slow

    def _db(self) -> sqlite3.Connection:
        self.home.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(self.home / "registre.sqlite")
        db.execute("create table if not exists comptes (id integer primary key, sub text unique not null, email text not null, nom text not null, "
                   "role text not null default '', packs text not null default '[]', cree text not null default current_timestamp)")
        db.execute("create table if not exists sessions (jeton text primary key, compte integer not null, expire real not null)")
        db.execute("create table if not exists membres (table_id text not null, compte integer not null, role text not null, primary key (table_id, compte))")
        db.execute("create table if not exists invitations (jeton text primary key, table_id text not null, role text not null, expire real not null, restant integer not null, par integer not null)")
        db.execute("create table if not exists ecrans (jeton text primary key, table_id text not null, expire real not null)")
        return db

    # ---- sign-in -------------------------------------------------------------------------------------------------
    def configured(self) -> bool:
        return bool(secret("DND_GOOGLE_CLIENT_ID") and secret("DND_GOOGLE_CLIENT_SECRET"))

    def begin(self, redirect_uri: str, next_path: str = "/") -> str:
        """The address to send the browser to. What must come back is remembered for ten minutes."""
        now = time.time()
        self.pending = {k: v for k, v in self.pending.items() if now - v["at"] < PENDING_SECONDS}
        state, verifier, nonce = secrets.token_urlsafe(24), secrets.token_urlsafe(48), secrets.token_urlsafe(16)
        self.pending[state] = {"verifier": verifier, "nonce": nonce, "at": now, "redirect": redirect_uri,
                               "next": next_path if next_path.startswith("/") and not next_path.startswith("//") else "/"}
        challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode("ascii")).digest()).rstrip(b"=").decode("ascii")
        return AUTH_URL + "?" + urllib.parse.urlencode({
            "client_id": secret("DND_GOOGLE_CLIENT_ID"), "redirect_uri": redirect_uri, "response_type": "code", "scope": "openid email profile",
            "state": state, "nonce": nonce, "code_challenge": challenge, "code_challenge_method": "S256", "prompt": "select_account"})

    async def finish(self, state: str, code: str) -> tuple[str, str]:
        """The second half: trade the code for who the person is. Returns (session token, where to go next). Raises ValueError with a reason."""
        wait = self.pending.pop(state or "", None)
        if not wait or time.time() - wait["at"] > PENDING_SECONDS or not code:
            raise ValueError("cette connexion a expiré ou n'a pas commencé ici : recommencez")
        async with httpx.AsyncClient(timeout=15) as http:
            got = await http.post(TOKEN_URL, data={"grant_type": "authorization_code", "code": code, "redirect_uri": wait["redirect"],
                                                   "client_id": secret("DND_GOOGLE_CLIENT_ID"), "client_secret": secret("DND_GOOGLE_CLIENT_SECRET"),
                                                   "code_verifier": wait["verifier"]})
        if got.status_code != 200:
            raise ValueError("Google a refusé cette connexion")
        try:
            body = got.json()["id_token"].split(".")[1]
            claims = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
        except (KeyError, ValueError, IndexError):
            raise ValueError("réponse de Google illisible")
        audience = claims.get("aud")
        if (claims.get("iss") not in ISSUERS or secret("DND_GOOGLE_CLIENT_ID") not in (audience if isinstance(audience, list) else [audience])
                or float(claims.get("exp", 0)) < time.time() or claims.get("nonce") != wait["nonce"] or not claims.get("sub")):
            raise ValueError("l'identité renvoyée par Google ne correspond pas à cette connexion")
        if not claims.get("email") or claims.get("email_verified") in (False, "false"):
            raise ValueError("cette adresse n'est pas vérifiée par Google")
        account = self.upsert(str(claims["sub"]), str(claims["email"]), str(claims.get("name") or claims["email"].split("@")[0]))
        return self.open_session(account["id"]), wait["next"]

    # ---- accounts and sessions -----------------------------------------------------------------------------------
    def upsert(self, sub: str, email: str, name: str) -> dict:
        boss = secret("DND_SUPER_ADMIN_EMAIL").lower()
        with self._db() as db:
            row = db.execute("select id from comptes where sub = ?", (sub,)).fetchone()
            if row:
                db.execute("update comptes set email = ? where id = ?", (email, row[0]))
            else:
                db.execute("insert into comptes (sub, email, nom) values (?, ?, ?)", (sub, email, name[:60]))
            if boss and email.lower() == boss:          # the owner of this server: every right, and the private rules pack
                db.execute("update comptes set role = 'super_admin', packs = ? where sub = ?", (json.dumps(["livres"]), sub))
        return self.by("sub", sub)

    def by(self, column: str, value) -> dict | None:
        assert column in ("id", "sub")
        with self._db() as db:
            row = db.execute(f"select id, email, nom, role, packs from comptes where {column} = ?", (value,)).fetchone()
        return {"id": row[0], "email": row[1], "nom": row[2], "role": row[3], "packs": json.loads(row[4])} if row else None

    def open_session(self, account_id: int) -> str:
        token = secrets.token_urlsafe(32)
        with self._db() as db:
            db.execute("delete from sessions where expire < ?", (time.time(),))
            db.execute("insert into sessions (jeton, compte, expire) values (?, ?, ?)", (_hash(token), account_id, time.time() + SESSION_DAYS * 86400))
        return token

    def who(self, token: str | None) -> dict | None:
        """The account behind a session cookie, or None."""
        if not token:
            return None
        with self._db() as db:
            row = db.execute("select compte from sessions where jeton = ? and expire > ?", (_hash(token), time.time())).fetchone()
        return self.by("id", row[0]) if row else None

    def close_session(self, token: str | None) -> None:
        if token:
            with self._db() as db:
                db.execute("delete from sessions where jeton = ?", (_hash(token),))

    # ---- who belongs to which table ------------------------------------------------------------------------------
    def join(self, table_id: str, account_id: int, role: str) -> None:
        assert role in ROLES
        with self._db() as db:
            db.execute("insert into membres (table_id, compte, role) values (?, ?, ?) on conflict (table_id, compte) do update set role = excluded.role", (table_id, account_id, role))

    def role(self, table_id: str, account: dict | None) -> str:
        """What this account is at this table: 'super_admin', 'maitre', 'joueur', 'spectateur', or '' for a stranger."""
        if not account:
            return ""
        if account["role"] == "super_admin":
            return "super_admin"
        with self._db() as db:
            row = db.execute("select role from membres where table_id = ? and compte = ?", (table_id, account["id"])).fetchone()
        return row[0] if row else ""

    def tables_of(self, account: dict) -> dict[str, str]:
        with self._db() as db:
            return dict(db.execute("select table_id, role from membres where compte = ?", (account["id"],)).fetchall())

    def members(self, table_id: str) -> list[dict]:
        with self._db() as db:
            return [{"nom": n, "role": r} for n, r in db.execute(
                "select c.nom, m.role from membres m join comptes c on c.id = m.compte where m.table_id = ? order by m.role, c.nom", (table_id,))]

    def leave(self, table_id: str, account_id: int) -> None:
        with self._db() as db:
            db.execute("delete from membres where table_id = ? and compte = ?", (table_id, account_id))

    def members_full(self, table_id: str) -> list[dict]:
        with self._db() as db:
            return [{"id": i, "nom": n, "role": r} for i, n, r in db.execute(
                "select c.id, c.nom, m.role from membres m join comptes c on c.id = m.compte where m.table_id = ? order by m.role, c.nom", (table_id,))]

    # ---- invitations: a link that makes whoever opens it, once signed in, a member of the table --------------------
    def invite(self, table_id: str, by: dict, role: str = "joueur", days: float = 7, uses: int = 6) -> str:
        """A new invitation. The token is returned once and kept only hashed."""
        if role not in ("joueur", "spectateur"):
            raise ValueError("une invitation donne le rôle de joueur ou de spectateur")
        days, uses = min(30.0, max(0.01, float(days))), min(50, max(1, int(uses)))
        token = secrets.token_urlsafe(18)
        with self._db() as db:
            db.execute("delete from invitations where expire < ? or restant < 1", (time.time(),))
            db.execute("insert into invitations (jeton, table_id, role, expire, restant, par) values (?, ?, ?, ?, ?, ?)",
                       (_hash(token), table_id, role, time.time() + days * 86400, uses, by["id"]))
        return token

    def invitation(self, token: str) -> dict | None:
        """What an invitation offers, if it still stands: {table_id, role, par (name), restant}."""
        with self._db() as db:
            row = db.execute("select i.table_id, i.role, c.nom, i.restant from invitations i join comptes c on c.id = i.par where i.jeton = ? and i.expire > ? and i.restant > 0",
                             (_hash(token or ""), time.time())).fetchone()
        return {"table_id": row[0], "role": row[1], "par": row[2], "restant": row[3]} if row else None

    def accept(self, token: str, account: dict) -> dict | None:
        """The account joins the table of this invitation. Someone already at the table keeps their place and uses nothing up."""
        offer = self.invitation(token)
        if not offer:
            return None
        with self._db() as db:
            had = db.execute("select role from membres where table_id = ? and compte = ?", (offer["table_id"], account["id"])).fetchone()
            if not had:
                used = db.execute("update invitations set restant = restant - 1 where jeton = ? and restant > 0", (_hash(token),)).rowcount
                if not used:
                    return None
                db.execute("insert into membres (table_id, compte, role) values (?, ?, ?)", (offer["table_id"], account["id"], offer["role"]))
            elif RANK.get(offer["role"], 0) > RANK.get(had[0], 0):          # a spectator handed a player's invitation becomes a player
                db.execute("update membres set role = ? where table_id = ? and compte = ?", (offer["role"], offer["table_id"], account["id"]))
        return offer

    def invitations(self, table_id: str) -> list[dict]:
        with self._db() as db:
            return [{"id": j[:10], "role": r, "restant": n, "expire": e, "par": c} for j, r, n, e, c in db.execute(
                "select i.jeton, i.role, i.restant, i.expire, c.nom from invitations i join comptes c on c.id = i.par where i.table_id = ? and i.expire > ? and i.restant > 0 order by i.expire",
                (table_id, time.time()))]

    def revoke(self, table_id: str, short: str) -> bool:
        with self._db() as db:
            return db.execute("delete from invitations where table_id = ? and substr(jeton, 1, 10) = ?", (table_id, short)).rowcount > 0

    # ---- the shared screen: no account, paired with a six-digit code shown to the table's master --------------------
    def screen_code(self, table_id: str) -> str:
        now = time.time()
        self.codes = {c: v for c, v in self.codes.items() if now - v["at"] < CODE_SECONDS and v["table"] != table_id}          # one code a table at a time
        code = f"{secrets.randbelow(10**6):06d}"
        while code in self.codes:
            code = f"{secrets.randbelow(10**6):06d}"
        self.codes[code] = {"table": table_id, "at": now}
        return code

    def pair(self, code: str, address: str) -> tuple[str, str] | None:
        """A screen types a code: (table id, the screen's own token) when the code stands. Five wrong codes from one address close the door for ten minutes."""
        now = time.time()
        late = [t for t in self.tries.get(address, []) if now - t < CODE_SECONDS]
        found = self.codes.get(str(code or "").strip())
        if len(late) >= 5 or not found or now - found["at"] > CODE_SECONDS:
            self.tries[address] = late + [now]
            return None
        del self.codes[str(code).strip()]
        token = secrets.token_urlsafe(32)
        with self._db() as db:
            db.execute("delete from ecrans where expire < ?", (now,))
            db.execute("insert into ecrans (jeton, table_id, expire) values (?, ?, ?)", (_hash(token), found["table"], now + SCREEN_DAYS * 86400))
        return found["table"], token

    def screen_of(self, token: str | None) -> str:
        """The table a shared screen was paired with, or ''."""
        if not token:
            return ""
        with self._db() as db:
            row = db.execute("select table_id from ecrans where jeton = ? and expire > ?", (_hash(token), time.time())).fetchone()
        return row[0] if row else ""

    def unpair(self, table_id: str) -> int:
        with self._db() as db:
            return db.execute("delete from ecrans where table_id = ?", (table_id,)).rowcount
