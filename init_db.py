import bcrypt

from db import Base, engine, SessionLocal
from models import User, Route, Trip, Booking, Ledger
from seed_data import build, DEMO_PASSWORD


def initialize():
    Base.metadata.create_all(engine)

    with SessionLocal.begin() as session:
        if session.query(User).first() is not None:
            print("Database already initialized.")
            return

        data = build()

        password_hash = bcrypt.hashpw(
            DEMO_PASSWORD.encode(),
            bcrypt.gensalt()
        ).decode()

        tables = [
            ("users", User),
            ("routes", Route),
            ("trips", Trip),
            ("bookings", Booking),
            ("ledger", Ledger),
        ]

        for name, model in tables:
            if session.query(model).first() is not None:
                raise RuntimeError(
                    "Database partially populated; inspect before seeding."
                )

        for name, model in tables:
            for row in data[name]:
                row = dict(row)

                if name == "users":
                    row["password_hash"] = password_hash

                session.add(model(**row))

            session.flush()

        print("Database initialized successfully.")


if __name__ == "__main__":
    initialize()