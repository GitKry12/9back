"""Check the local app with a transaction that rolls back every test write."""
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from db import engine, get_db
from demo_client import bearer
from main import app

COURSE = "web-security"
ROWS = [
    ("GET /courses", "GET", "/courses", None, (200, 200, 200)),
    ("GET /me", "GET", "/me", None, (401, 200, 200)),
    ("GET /enrollments", "GET", "/enrollments", None, (401, 403, 200)),
    ("POST /enrollments, for yourself", "POST", "/enrollments",
     {"courseId": COURSE, "studentId": 1}, (401, 201, None)),
    ("POST /enrollments, for another", "POST", "/enrollments",
     {"courseId": COURSE, "studentId": 2}, (401, 403, 201)),
]

with engine.connect() as connection:
    transaction = connection.begin()

    def session():
        with Session(bind=connection, join_transaction_mode="create_savepoint") as db:
            yield db

    app.dependency_overrides[get_db] = session
    try:
        with TestClient(app) as client:
            roles = [{}, bearer(client, "aigerim@example.com"), bearer(client, "admin@example.com")]
            total = passed = 0
            print("request | anonymous | student | admin")
            for title, method, path, body, statuses in ROWS:
                result = []
                for headers, expected in zip(roles, statuses):
                    if expected is None:
                        result.append("-")
                        continue
                    response = client.request(method, path, json=body, headers=headers)
                    challenge = response.headers.get("www-authenticate")
                    ok = response.status_code == expected and challenge == ("Bearer" if expected == 401 else None)
                    result.append(str(response.status_code) if ok else f"FAIL {response.status_code}/{expected}")
                    total += 1
                    passed += ok
                print(title, *result, sep=" | ")
    finally:
        del app.dependency_overrides[get_db]
        transaction.rollback()
print(f"{passed} of {total} as expected")
raise SystemExit(passed != total)
