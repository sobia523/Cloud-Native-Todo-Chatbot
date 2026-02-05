from src.database.engine import engine
from sqlmodel import SQLModel
# Import models to ensure they are registered
from src.models import User, Task, Conversation, Message

print("Dropping all tables...")
SQLModel.metadata.drop_all(engine)
print("Tables dropped.")
