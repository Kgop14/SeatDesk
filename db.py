import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker
load_dotenv()
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./seatdesk.db')
engine = create_engine(DATABASE_URL)
if engine.dialect.name == 'sqlite':
    @event.listens_for(engine, 'connect')
    def foreign_keys(connection, record):
        connection.execute('PRAGMA foreign_keys=ON')
SessionLocal = sessionmaker(bind=engine)
class Base(DeclarativeBase): pass
def get_db():
    session = SessionLocal()
    try: yield session
    finally: session.close()
