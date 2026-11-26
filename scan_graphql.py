"""Inspect the registered Strawberry fields locally without executing mutations."""
from graphql_api import schema

fields = {
    "Query": ("courses", "course", "me", "students", "student", "enrollments"),
    "Course": ("enrollments",),
    "Student": ("enrollments", "email"),
    "Mutation": ("enroll", "like_course"),
}

closed = 0
total = 0
for type_name, names in fields.items():
    definition = schema.get_type_by_name(type_name)
    by_name = {field.python_name: field for field in definition.fields}
    for name in names:
        field = by_name[name]
        permissions = [cls.__name__ for cls in field.permission_classes]
        state = ", ".join(permissions) or "public"
        graphql_name = schema.config.name_converter.from_field(field)
        print(f"{type_name}.{graphql_name:<18} {state}")
        total += 1
        closed += bool(permissions)
print(f"{total} fields: {closed} protected, {total - closed} public")
