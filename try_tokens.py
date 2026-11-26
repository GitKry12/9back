"""Regression tests on the local application. Test credentials never leave the process."""
from datetime import datetime, timedelta, timezone
from secrets import token_hex

import jwt
from fastapi.testclient import TestClient
from sqlalchemy import select

from config import settings
from db import SessionLocal
from main import app
from models import User
from security import ALGORITHM, ISSUER, create_access_token

with SessionLocal() as db:
    account_id = db.scalars(select(User.id).where(User.email == "aigerim@example.com")).one()
    missing_id = db.scalars(select(User.id).order_by(User.id.desc())).first() + 1

now = datetime.now(timezone.utc)
base = {"sub": str(account_id), "iss": ISSUER, "iat": now, "exp": now + timedelta(minutes=15)}


def fixture(**claims):
    return jwt.encode({**base, **claims}, settings.secret_key, algorithm=ALGORITHM)


valid = create_access_token(account_id)
cases = [
    ("valid", valid, 200),
    ("expired", fixture(exp=now - timedelta(minutes=1)), 401),
    ("untrusted key", jwt.encode(base, token_hex(32), algorithm=ALGORITHM), 401),
    ("wrong issuer", fixture(iss="test-issuer"), 401),
    ("missing expiry", jwt.encode({k: v for k, v in base.items() if k != "exp"},
                                  settings.secret_key, algorithm=ALGORITHM), 401),
    ("non-numeric subject", fixture(sub="invalid"), 401),
    ("missing account", create_access_token(missing_id), 401),
    ("damaged signature", valid.rsplit(".", 1)[0] + ".invalid", 401),
    ("missing signature", valid.rsplit(".", 1)[0] + ".", 401),
]

passed = 0
with TestClient(app) as client:
    for label, token, expected in cases:
        r = client.get("/me", headers={"Authorization": f"Bearer {token}"})
        ok = r.status_code == expected
        if expected == 401:
            ok = ok and r.headers.get("www-authenticate") == "Bearer"
        print("ok" if ok else "FAIL", label, r.status_code)
        passed += ok
print(f"{passed} of {len(cases)} as expected")
raise SystemExit(passed != len(cases))
