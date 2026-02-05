from src.main import app
from fastapi.routing import APIRoute

print("All registered routes:")
for route in app.routes:
    if isinstance(route, APIRoute):
        print(f"Path: {route.path:50} | Methods: {route.methods} | Name: {route.name}")
