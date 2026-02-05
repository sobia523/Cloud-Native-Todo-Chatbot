from src.database.engine import engine
from sqlalchemy import inspect

inspector = inspect(engine)
try:
    columns = inspector.get_columns('task')
    print('Task table columns:')
    for col in columns:
        print(f"  - {col['name']}: {col['type']}")

    status_exists = any(col['name'] == 'status' for col in columns)
    if status_exists:
        print("\nSUCCESS: Status column exists")
    else:
        print("\nFAILURE: Status column missing")
except Exception as e:
    print(f"Error inspecting table: {e}")
