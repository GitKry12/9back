"""Authenticate the checks against the four local seed accounts."""
from seed_users import USERS


def bearer(client, email):
    password = next(p for address, _, _, p in USERS if address == email)
    response = client.post("/auth/login", data={"username": email, "password": password})
    response.raise_for_status()
    return {"Authorization": "Bearer " + response.json()["access_token"]}
