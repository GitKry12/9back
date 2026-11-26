"""Inventory bearer declarations from the local application's OpenAPI schema."""
from main import app

public = []
for path, methods in app.openapi()["paths"].items():
    if path in {"/auth/login", "/graphql"}:
        continue
    for method, operation in methods.items():
        label = f"{method.upper()} {path}"
        protected = bool(operation.get("security"))
        print(f"{label:<40} {'bearer dependency' if protected else 'public'}")
        if not protected:
            public.append(label)
print(f"Open without a bearer declaration: {len(public)}")
for label in public:
    print(label)
