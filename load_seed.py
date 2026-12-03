import bcrypt
from db import Base, engine, SessionLocal
from models import User, Route, Trip, Booking, Ledger
from seed_data import build, DEMO_PASSWORD

def load():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    data = build()
    with SessionLocal.begin() as session:
        for name, model in [('users',User),('routes',Route),('trips',Trip),('bookings',Booking),('ledger',Ledger)]:
            for row in data[name]:
                if name == 'users': row['password_hash'] = bcrypt.hashpw(DEMO_PASSWORD.encode(), bcrypt.gensalt()).decode()
                session.add(model(**row))
            session.flush()
    print('loaded: ' + ' '.join(f'{k}={len(data[k])}' for k in ('users','routes','trips','bookings','ledger')))
if __name__ == '__main__': load()
