# SeatDesk

SeatDesk is a full-stack bus reservation and operations application built with Python, FastAPI, SQLAlchemy, SQLite, HTML, CSS and JavaScript. It supports trip discovery, role-based authentication, seat holds, booking confirmation, cancellation and refunds, operator reporting, timetable merging, mock AI trip search and advisory search.

## Live deployment

| Resource | URL |
|---|---|
| Frontend (Vercel) | https://seat-desk-tau.vercel.app |
| Backend (Railway) | https://seatdesk-production-9b638b9e.up.railway.app |
| Swagger API documentation | https://seatdesk-production-9b638b9e.up.railway.app/docs |
| Health endpoint | https://seatdesk-production-9b638b9e.up.railway.app/health |
| GitHub repository | https://github.com/Kgop14/SeatDesk |

### Demo accounts

All seeded accounts use the public assignment demo password `SeatDesk@2026`.

| Role | Email |
|---|---|
| Passenger | `aarav@mail.test` |
| Passenger | `diya@mail.test` |
| Operator | `ops.manager@seatdesk.test` |
| Operator | `ops.lead@seatdesk.test` |
| Conductor | `conductor.one@seatdesk.test` |
| Conductor | `conductor.two@seatdesk.test` |

The deterministic seed contains 20 users, 10 routes, 50 trips, 110 bookings and 102 ledger entries. These are demo credentials, not production accounts.

## Project structure

| File or directory | Purpose |
|---|---|
| `main.py` | FastAPI application and API endpoints |
| `db.py` | SQLAlchemy engine, sessions and SQLite foreign-key enforcement |
| `models.py` | Relational database models |
| `seed_data.py` | Deterministic assignment data |
| `init_db.py` | Non-destructive database initialization for deployment |
| `load_seed.py` | Destructive reset and seed loader for local testing |
| `verify.py` | Automated verification |
| `mock_llm.py` | Offline mock model |
| `advisories.py` | Advisory data and search support |
| `sql/` | SQL reporting queries |
| `web/` | Browser frontend |
| `web/js/api.js` | Frontend API configuration and requests |
| `.env.example` | Environment configuration template |
| `requirements.txt` | Python dependencies |

## Local setup

Windows PowerShell, from the repository root (Python 3.11–3.13 recommended):

```powershell
git clone https://github.com/Kgop14/SeatDesk.git
cd SeatDesk
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python init_db.py
python -m uvicorn main:app --port 8000
```

For local API testing, set the API base URL in `web/js/api.js` to `http://127.0.0.1:8000` (restore the Railway URL before deploying to Vercel).

If PowerShell blocks virtual environment activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` and retry.

In a second terminal from the repository root:

```powershell
py -m http.server 5500 --directory web
```

Open `http://localhost:5500`. API docs: `http://127.0.0.1:8000/docs`. Alternatively the API serves the same page at `http://127.0.0.1:8000/`.

Linux/macOS: use `python3 -m venv .venv`, `source .venv/bin/activate`, `cp .env.example .env`, then the same Python commands; serve web with `python -m http.server 5500 --directory web`.

To repeat automated verification, stop the server and run `python verify.py`. This resets the database and removes any bookings you created. Restart the server afterward.

## Configuration

`DATABASE_URL` defaults to `sqlite:///./seatdesk.db`. `JWT_SECRET` is a development-only signing key; replace it for non-demo use. `JWT_EXPIRE_MINUTES` defaults to 60. `LLM_MODE=mock` uses the supplied offline model; `GEMINI_API_KEY` is blank. Optional hosted database and model integrations are not implemented; this build intentionally uses SQLite and mock mode. The API uses the SQLAlchemy engine with SQLite-specific transactional SQL. A PostgreSQL port would need to replace that SQL and reset sequences after inserting explicit IDs. Booking rules use the fixed desk clock; JWT expiry uses real time.

### Environment variables

| Variable | Value / purpose |
|---|---|
| `DATABASE_URL` | `sqlite:///./seatdesk.db` (default) |
| `JWT_SECRET` | Set a strong private signing key; never commit it |
| `JWT_EXPIRE_MINUTES` | `60` |
| `LLM_MODE` | `mock` |
| `GEMINI_API_KEY` | Blank in mock mode |
| `CORS_ORIGINS` | `https://seat-desk-tau.vercel.app,http://localhost:5500` for Railway |

Generate a private JWT signing key with `python -c "import secrets; print(secrets.token_hex(32))"`. Keep `.env`, database files and JWT tokens out of Git.

## Deployment instructions

### Railway backend

Connect the GitHub repository and configure the backend environment variables above. Set the recommended custom start command to:

```bash
python init_db.py && uvicorn main:app --host 0.0.0.0 --port $PORT
```

`init_db.py` creates missing tables and seeds an empty database without dropping existing tables. It skips seeding when users already exist; this does not guarantee that every other table is populated. The older `load_seed.py` drops all tables and must not be used as a routine deployment start command.

For durable SQLite storage, attach a Railway volume at `/data` and configure `DATABASE_URL=sqlite:////data/seatdesk.db`. Back up or migrate any existing database before switching paths. Volume configuration has not been verified.

### Vercel frontend

Deploy the static `web/` directory from the repository. Set the API base URL in `web/js/api.js` to:

```javascript
const API = 'https://seatdesk-production-9b638b9e.up.railway.app';
```

Redeploy after changes. Backend secrets belong on Railway, not in browser JavaScript or the Vercel frontend.

### Live deployment verification (10 December 2026)

| Check | Observed status |
|---|---|
| Railway `GET /health` | HTTP 200, `{"status":"ok"}` |
| CORS preflight for `POST /auth/login` | HTTP 200; correct Vercel origin allowed |
| Safe initialization script | Local execution returned `Database already initialized.` |
| GitHub initialization update | Commit `aa50e7c` pushed to `main` |
| Live `GET /trips` | Previously returned HTTP 500; successful retest not recorded |
| Live `POST /auth/login` | Latest reported response HTTP 401; successful demo login not yet recorded |
| Railway initialization / persistent volume | Not independently verified |
| Browser F1–F10 | Full successful run not yet recorded |

The HTTP 401 response confirms that the login endpoint is reachable, but does not establish that the deployed database contains valid demo credentials. Check the request payload and Railway database if correct demo credentials are rejected.

Run these checks from PowerShell:

```powershell
curl.exe -i "https://seatdesk-production-9b638b9e.up.railway.app/health"
curl.exe -i -H "Origin: https://seat-desk-tau.vercel.app" "https://seatdesk-production-9b638b9e.up.railway.app/trips"
$body = @{email="aarav@mail.test"; password="SeatDesk@2026"} | ConvertTo-Json
Invoke-RestMethod -Uri "https://seatdesk-production-9b638b9e.up.railway.app/auth/login" -Method Post -ContentType "application/json" -Body $body
```

Expected successful login: HTTP 200 with a bearer access token. Do not publish the token. For HTTP 500, inspect Railway deployment logs for the Python traceback.

## Endpoint table


| **Method and path**                         | **Who may call it**                             | **Success**                                           | **Failure cases**                                                                                                 |
| ------------------------------------------- | ----------------------------------------------- | ----------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| `GET /health`                               | anyone                                          | 200 `{"status": "ok"}`                                | —                                                                                                                 |
| `POST /auth/register`                       | anyone                                          | 201 `{"access_token": "...", "token_type": "bearer"}` | 400 email already registered; 422 password shorter than 8 characters or longer than 72 bytes, or a missing field  |
| `POST /auth/login`                          | anyone                                          | 200 same token body                                   | 401 with `detail` exactly `Wrong email or password` (the same text for an unknown email and for a wrong password) |
| `GET /auth/me`                              | any signed-in user                              | 200 `{id, email, full_name, role}`                    | 401 missing, invalid or expired token                                                                             |
| `GET /trips`                                | anyone                                          | 200 page of trips                                     | 422 invalid query values                                                                                          |
| `GET /trips/{trip_id}`                      | anyone                                          | 200 one trip                                          | 404 unknown trip                                                                                                  |
| `POST /bookings`                            | `passenger`                                     | 201 the new booking                                   | 401, 403, 422, 404, 400 (see below)                                                                               |
| `GET /bookings`                             | `passenger` (own bookings) and `operator` (all) | 200 page of bookings                                  | 401; 403 for `conductor`                                                                                          |
| `POST /bookings/{booking_id}/pay`           | `passenger` who owns it                         | 200 the booking, now `confirmed`                      | 403 not the owner; 400 not `held`; 404                                                                            |
| `PATCH /bookings/{booking_id}/status`       | `operator`, `conductor`                         | 200 the booking                                       | 403 other roles; 400 invalid move; 422 status other than `boarded` or `completed`; 404                            |
| `POST /bookings/{booking_id}/cancel`        | `passenger` who owns it                         | 200 `{"id", "status": "cancelled", "refund_inr"}`     | 403 not the owner; 400 not cancellable; 404                                                                       |
| `GET /operator/summary`                     | `operator`                                      | 200 summary                                           | 401; 403 other roles                                                                                              |
| `POST /operator/release-stale-holds`        | `operator`                                      | 200 `{"released": n, "booking_ids": [...]}`           | 401; 403 other roles                                                                                              |
| `GET /routes/{route_id}/timetable` (Part C) | anyone                                          | 200 merged list of trips                              | 404 unknown route; 422 missing `operator_a` or `operator_b`                                                       |
| `POST /ai/search` (Part C)                  | anyone                                          | 200 `{parsed, total, trips}`                          | 422 invalid body; 502 empty or invalid model reply                                                                |
| `GET /advisories/search` (Part C)           | anyone                                          | 200 ranked list                                       | 422 `q` missing or shorter than 3 characters, or `top_k` outside 1 to 8                                           |


## Algorithms

| Function | Time complexity | Measured count |
|---|---|---|
| merge_sorted | O(n+m) | — |
| second_highest_fare | O(n) | — |
| duplicate_bookings | O(n+d log d), d duplicate pairs | — |
| pairs_for_budget_nested | O(n²) | 1225 comparisons |
| pairs_for_budget_hashed | O(n+k log k), k matching pairs | 50 complement lookups |

Dictionary lookup is expected constant time because hashing locates a bucket without scanning the list.

## Historical local verification log

The following output is retained from the original README and was observed with FastAPI TestClient, SQLite and bcrypt 4.2.0. Status codes were asserted; the final revenue was asserted. Tokens are redacted. Browser checkpoints have not been executed in a real browser and must be recorded locally before submission.

R3 interpretation: An inner join returns 46 distinct trips with bookings. COUNT(*) would give 1 for each empty trip because the left join produces a null-extended row, whereas COUNT(b.id) ignores NULL.

```text
loaded: users=20 routes=10 trips=50 bookings=110 ledger=102
loaded: users=20 routes=10 trips=50 bookings=110 ledger=102
['-- R1', "SELECT r.origin,r.destination,COUNT(b.id) AS bookings,SUM(b.seats) AS seats,SUM(b.amount_inr) AS amount_inr FROM bookings b JOIN trips t ON t.id=b.trip_id JOIN routes r ON r.id=t.route_id WHERE b.status!='cancelled' GROUP BY r.id,r.origin,r.destination"] [('Bengaluru', 'Chennai', 6, 24, 16440), ('Chennai', 'Bengaluru', 9, 21, 12230), ('Bengaluru', 'Hyderabad', 11, 27, 33070), ('Hyderabad', 'Bengaluru', 7, 21, 27900), ('Pune', 'Mumbai', 8, 21, 6620), ('Mumbai', 'Pune', 10, 29, 9730), ('Mumbai', 'Goa', 7, 17, 15450), ('Goa', 'Mumbai', 16, 38, 37440), ('Pune', 'Goa', 8, 24, 22100), ('Hyderabad', 'Pune', 10, 18, 14220)]
['', '-- R2'] [('AC Seater', 67750), ('AC Sleeper', 70000)]
['', '-- R3'] [(13, 'Bengaluru', 'Hyderabad', 0), (17, 'Hyderabad', 'Bengaluru', 0), (20, 'Hyderabad', 'Bengaluru', 0), (50, 'Hyderabad', 'Pune', 0)]
['', '-- R4'] [(8, '2026-12-01 08:40:00'), (11, '2026-12-01 08:02:00'), (14, '2026-12-01 08:34:00'), (25, '2026-12-01 08:02:00'), (28, '2026-12-01 08:07:00'), (58, '2026-12-01 08:41:00'), (63, '2026-12-01 08:44:00'), (78, '2026-12-01 08:29:00'), (104, '2026-12-01 08:36:00'), (105, '2026-12-01 08:09:00'), (106, '2026-12-01 08:20:00'), (107, '2026-12-01 08:21:00')]
['', '-- R5'] [('charge', 90, 195670), ('refund', 12, 12965)]
W01 GET /health 200 {"status": "ok"}
W02 POST /auth/login 401 {"detail": "Wrong email or password"}
W03 GET /auth/me 200 {"id": 5, "email": "aarav@mail.test", "full_name": "Aarav Rao", "role": "passenger"}
W04 GET /auth/me 401 {"detail": "Invalid or missing token"}
W05 POST /auth/register 201 {"access_token": "<redacted>", "token_type": "bearer"}
W06 POST /auth/register 400 {"detail": "Email already registered"}
W07 POST /auth/register 422 {"detail": [{"type": "string_too_short", "loc": ["body", "password"], "msg": "String should have at least 8 characters", "input": "short", "ctx": {"min_length": 8}}]}
W08 GET /trips 200 {"total": 40, "page": 1, "limit": 10, "items": [{"id": 2, "origin": "Bengaluru", "destination": "Chennai", "operator": "Highway Kings", "departure_at": "2026-12-01 18:00:00", "bus_type": "AC Sleeper", "fare_inr": 920, "seats_left": 26}, {"id": 3, "origin": "Bengaluru", "destination": "Chennai", "operator": "Coastline Express", "departure_at": "2026-12-02 06:15:00", "bus_type": "AC Seater", "fare_inr": 690, "seats_left": 36}, {"id": 4, "origin": "Bengaluru", "destination": "Chennai", "operator": "Highway Kings", "departure_at": "2026-12-02 21:45:00", "bus_type": "AC Sleeper", "fare_inr": 900, "seats_left": 26}, {"id": 5, "origin": "Bengaluru", "destination": "Chennai", "operator": "Coastline Express", "departure_at": "2026-12-03 10:00:00", "bus_type": "Non-AC Seater", "fare_inr": 450, "seats_left": 36}, {"id": 7, "origin": "Chennai", "destination": "Bengaluru", "operator": "Highway Kings", "departure_at": "2026-12-01 18:00:00", "bus_type": "AC Sleeper", "fare_inr": 930, "seats_left": 25}, {"id": 8, "origin": "Chennai", "destination": "Bengaluru", "operator": "Coastline Express", "departure_at": "2026-12-02 06:15:00", "bus_type": "Non-AC Seater", "fare_inr": 480, "seats_left": 38}, {"id": 9, "origin": "Chennai", "destination": "Bengaluru", "operator": "Highway Kings", "departure_at": "2026-12-02 21:45:00", "bus_type": "Non-AC Seater", "fare_inr": 460, "seats_left": 42}, {"id": 10, "origin": "Chennai", "destination": "Bengaluru", "operator": "Coastline Express", "departure_at": "2026-12-03 10:00:00", "bus_type": "Non-AC Seater", "fare_inr": 470, "seats_left": 38}, {"id": 12, "origin": "Bengaluru", "destination": "Hyderabad", "operator": "Highway Kings", "departure_at": "2026-12-01 18:00:00", "bus_type": "Non-AC Seater", "fare_inr": 770, "seats_left": 37}, {"id": 13, "origin": "Bengaluru", "destination": "Hyderabad", "operator": "Coastline Express", "departure_at": "2026-12-02 06:15:00", "bus_type": "AC Seater", "fare_inr": 1090, "seats_left": 40}]}
W09 GET /trips?origin=Pune&destination=Goa 200 {"total": 4, "page": 1, "limit": 10, "items": [{"id": 42, "origin": "Pune", "destination": "Goa", "operator": "Highway Kings", "departure_at": "2026-12-01 18:00:00", "bus_type": "Non-AC Seater", "fare_inr": 620, "seats_left": 41}, {"id": 43, "origin": "Pune", "destination": "Goa", "operator": "Coastline Express", "departure_at": "2026-12-02 06:15:00", "bus_type": "Non-AC Seater", "fare_inr": 610, "seats_left": 37}, {"id": 44, "origin": "Pune", "destination": "Goa", "operator": "Highway Kings", "departure_at": "2026-12-02 21:45:00", "bus_type": "AC Sleeper", "fare_inr": 1170, "seats_left": 23}, {"id": 45, "origin": "Pune", "destination": "Goa", "operator": "Coastline Express", "departure_at": "2026-12-03 10:00:00", "bus_type": "AC Seater", "fare_inr": 890, "seats_left": 38}]}
W10 GET /trips?max_fare=600 200 {"total": 12, "page": 1, "limit": 10, "items": [{"id": 5, "origin": "Bengaluru", "destination": "Chennai", "operator": "Coastline Express", "departure_at": "2026-12-03 10:00:00", "bus_type": "Non-AC Seater", "fare_inr": 450, "seats_left": 36}, {"id": 8, "origin": "Chennai", "destination": "Bengaluru", "operator": "Coastline Express", "departure_at": "2026-12-02 06:15:00", "bus_type": "Non-AC Seater", "fare_inr": 480, "seats_left": 38}, {"id": 9, "origin": "Chennai", "destination": "Bengaluru", "operator": "Highway Kings", "departure_at": "2026-12-02 21:45:00", "bus_type": "Non-AC Seater", "fare_inr": 460, "seats_left": 42}, {"id": 10, "origin": "Chennai", "destination": "Bengaluru", "operator": "Coastline Express", "departure_at": "2026-12-03 10:00:00", "bus_type": "Non-AC Seater", "fare_inr": 470, "seats_left": 38}, {"id": 22, "origin": "Pune", "destination": "Mumbai", "operator": "Highway Kings", "departure_at": "2026-12-01 18:00:00", "bus_type": "AC Seater", "fare_inr": 280, "seats_left": 35}, {"id": 23, "origin": "Pune", "destination": "Mumbai", "operator": "Coastline Express", "departure_at": "2026-12-02 06:15:00", "bus_type": "AC Seater", "fare_inr": 280, "seats_left": 38}, {"id": 24, "origin": "Pune", "destination": "Mumbai", "operator": "Highway Kings", "departure_at": "2026-12-02 21:45:00", "bus_type": "AC Sleeper", "fare_inr": 390, "seats_left": 27}, {"id": 25, "origin": "Pune", "destination": "Mumbai", "operator": "Coastline Express", "departure_at": "2026-12-03 10:00:00", "bus_type": "AC Seater", "fare_inr": 310, "seats_left": 33}, {"id": 27, "origin": "Mumbai", "destination": "Pune", "operator": "Highway Kings", "departure_at": "2026-12-01 18:00:00", "bus_type": "AC Seater", "fare_inr": 290, "seats_left": 32}, {"id": 28, "origin": "Mumbai", "destination": "Pune", "operator": "Coastline Express", "departure_at": "2026-12-02 06:15:00", "bus_type": "AC Sleeper", "fare_inr": 390, "seats_left": 25}]}
W11 GET /trips?origin=pune&destination=goa&max_fare=800 200 {"total": 2, "page": 1, "limit": 10, "items": [{"id": 42, "origin": "Pune", "destination": "Goa", "operator": "Highway Kings", "departure_at": "2026-12-01 18:00:00", "bus_type": "Non-AC Seater", "fare_inr": 620, "seats_left": 41}, {"id": 43, "origin": "Pune", "destination": "Goa", "operator": "Coastline Express", "departure_at": "2026-12-02 06:15:00", "bus_type": "Non-AC Seater", "fare_inr": 610, "seats_left": 37}]}
W12 GET /trips?page=2&limit=15 200 {"total": 40, "page": 2, "limit": 15, "items": [{"id": 20, "origin": "Hyderabad", "destination": "Bengaluru", "operator": "Coastline Express", "departure_at": "2026-12-03 10:00:00", "bus_type": "AC Seater", "fare_inr": 1120, "seats_left": 40}, {"id": 22, "origin": "Pune", "destination": "Mumbai", "operator": "Highway Kings", "departure_at": "2026-12-01 18:00:00", "bus_type": "AC Seater", "fare_inr": 280, "seats_left": 35}, {"id": 23, "origin": "Pune", "destination": "Mumbai", "operator": "Coastline Express", "departure_at": "2026-12-02 06:15:00", "bus_type": "AC Seater", "fare_inr": 280, "seats_left": 38}, {"id": 24, "origin": "Pune", "destination": "Mumbai", "operator": "Highway Kings", "departure_at": "2026-12-02 21:45:00", "bus_type": "AC Sleeper", "fare_inr": 390, "seats_left": 27}, {"id": 25, "origin": "Pune", "destination": "Mumbai", "operator": "Coastline Express", "departure_at": "2026-12-03 10:00:00", "bus_type": "AC Seater", "fare_inr": 310, "seats_left": 33}, {"id": 27, "origin": "Mumbai", "destination": "Pune", "operator": "Highway Kings", "departure_at": "2026-12-01 18:00:00", "bus_type": "AC Seater", "fare_inr": 290, "seats_left": 32}, {"id": 28, "origin": "Mumbai", "destination": "Pune", "operator": "Coastline Express", "departure_at": "2026-12-02 06:15:00", "bus_type": "AC Sleeper", "fare_inr": 390, "seats_left": 25}, {"id": 29, "origin": "Mumbai", "destination": "Pune", "operator": "Highway Kings", "departure_at": "2026-12-02 21:45:00", "bus_type": "AC Seater", "fare_inr": 320, "seats_left": 31}, {"id": 30, "origin": "Mumbai", "destination": "Pune", "operator": "Coastline Express", "departure_at": "2026-12-03 10:00:00", "bus_type": "AC Sleeper", "fare_inr": 420, "seats_left": 26}, {"id": 32, "origin": "Mumbai", "destination": "Goa", "operator": "Highway Kings", "departure_at": "2026-12-01 18:00:00", "bus_type": "AC Seater", "fare_inr": 1160, "seats_left": 39}, {"id": 33, "origin": "Mumbai", "destination": "Goa", "operator": "Coastline Express", "departure_at": "2026-12-02 06:15:00", "bus_type": "AC Seater", "fare_inr": 1130, "seats_left": 39}, {"id": 34, "origin": "Mumbai", "destination": "Goa", "operator": "Highway Kings", "departure_at": "2026-12-02 21:45:00", "bus_type": "Non-AC Seater", "fare_inr": 810, "seats_left": 39}, {"id": 35, "origin": "Mumbai", "destination": "Goa", "operator": "Coastline Express", "departure_at": "2026-12-03 10:00:00", "bus_type": "Non-AC Seater", "fare_inr": 800, "seats_left": 37}, {"id": 37, "origin": "Goa", "destination": "Mumbai", "operator": "Highway Kings", "departure_at": "2026-12-01 18:00:00", "bus_type": "AC Seater", "fare_inr": 1160, "seats_left": 36}, {"id": 38, "origin": "Goa", "destination": "Mumbai", "operator": "Coastline Express", "departure_at": "2026-12-02 06:15:00", "bus_type": "Non-AC Seater", "fare_inr": 780, "seats_left": 40}]}
W13 GET /trips?max_fare=0 422 {"detail": [{"type": "greater_than", "loc": ["query", "max_fare"], "msg": "Input should be greater than 0", "input": "0", "ctx": {"gt": 0}}]}
W13 GET /trips?limit=51 422 {"detail": [{"type": "less_than_equal", "loc": ["query", "limit"], "msg": "Input should be less than or equal to 50", "input": "51", "ctx": {"le": 50}}]}
W14 GET /trips/22 200 {"id": 22, "origin": "Pune", "destination": "Mumbai", "operator": "Highway Kings", "departure_at": "2026-12-01 18:00:00", "bus_type": "AC Seater", "fare_inr": 280, "seats_left": 35}
W14 GET /trips/999 404 {"detail": "Trip not found"}
W15 GET /operator/summary 403 {"detail": "Forbidden"}
W16 GET /operator/summary 200 {"revenue_inr": 182705, "bookings_by_status": {"cancelled": 18, "completed": 16, "confirmed": 62, "held": 14}, "busiest_route": "Goa to Mumbai", "busiest_route_seats": 38}
W17 POST /operator/release-stale-holds 200 {"released": 12, "booking_ids": [8, 11, 14, 25, 28, 58, 63, 78, 104, 105, 106, 107]}
W17 POST /operator/release-stale-holds 200 {"released": 0, "booking_ids": []}
W18 GET /operator/summary 200 {"revenue_inr": 182705, "bookings_by_status": {"cancelled": 30, "completed": 16, "confirmed": 62, "held": 2}, "busiest_route": "Goa to Mumbai", "busiest_route_seats": 34}
W19 POST /bookings 201 {"id": 111, "trip_id": 22, "passenger_id": 5, "seats": 3, "amount_inr": 840, "status": "held", "created_at": "2026-12-01 09:00:00"}
W19 GET /trips/22 200 {"id": 22, "origin": "Pune", "destination": "Mumbai", "operator": "Highway Kings", "departure_at": "2026-12-01 18:00:00", "bus_type": "AC Seater", "fare_inr": 280, "seats_left": 32}
W20 POST /bookings 422 {"detail": [{"type": "greater_than_equal", "loc": ["body", "seats"], "msg": "Input should be greater than or equal to 1", "input": 0, "ctx": {"ge": 1}}]}
W20 POST /bookings 422 {"detail": [{"type": "less_than_equal", "loc": ["body", "seats"], "msg": "Input should be less than or equal to 6", "input": 7, "ctx": {"le": 6}}]}
W20 POST /bookings 404 {"detail": "Trip not found"}
W20 POST /bookings 400 {"detail": "Trip already departed"}
W20 POST /bookings 403 {"detail": "Forbidden"}
W20 POST /bookings 401 {"detail": "Invalid or missing token"}
W21 POST /bookings 201 {"id": 112, "trip_id": 15, "passenger_id": 5, "seats": 6, "amount_inr": 8940, "status": "held", "created_at": "2026-12-01 09:00:00"}
W21 POST /bookings 201 {"id": 113, "trip_id": 15, "passenger_id": 5, "seats": 6, "amount_inr": 8940, "status": "held", "created_at": "2026-12-01 09:00:00"}
W21 POST /bookings 201 {"id": 114, "trip_id": 15, "passenger_id": 5, "seats": 6, "amount_inr": 8940, "status": "held", "created_at": "2026-12-01 09:00:00"}
W21 POST /bookings 201 {"id": 115, "trip_id": 15, "passenger_id": 5, "seats": 6, "amount_inr": 8940, "status": "held", "created_at": "2026-12-01 09:00:00"}
W21 GET /trips/15 200 {"id": 15, "origin": "Bengaluru", "destination": "Hyderabad", "operator": "Coastline Express", "departure_at": "2026-12-03 10:00:00", "bus_type": "AC Sleeper", "fare_inr": 1490, "seats_left": 0}
W21 POST /bookings 400 {"detail": "Only 0 seats are left"}
W22 POST /bookings/111/pay 403 {"detail": "Forbidden"}
W22 POST /bookings/111/pay 200 {"id": 111, "trip_id": 22, "passenger_id": 5, "seats": 3, "amount_inr": 840, "status": "confirmed", "created_at": "2026-12-01 09:00:00"}
W22 POST /bookings/111/pay 400 {"detail": "Booking is not held"}
W23 GET /operator/summary 200 {"revenue_inr": 183545, "bookings_by_status": {"cancelled": 30, "completed": 16, "confirmed": 63, "held": 6}, "busiest_route": "Bengaluru to Hyderabad", "busiest_route_seats": 47}
W24 PATCH /bookings/111/status 403 {"detail": "Forbidden"}
W24 PATCH /bookings/111/status 400 {"detail": "Invalid transition"}
W24 PATCH /bookings/111/status 422 {"detail": [{"type": "literal_error", "loc": ["body", "status"], "msg": "Input should be 'boarded' or 'completed'", "input": "held", "ctx": {"expected": "'boarded' or 'completed'"}}]}
W24 PATCH /bookings/111/status 200 {"id": 111, "trip_id": 22, "passenger_id": 5, "seats": 3, "amount_inr": 840, "status": "boarded", "created_at": "2026-12-01 09:00:00"}
W24 PATCH /bookings/111/status 400 {"detail": "Invalid transition"}
W24 PATCH /bookings/111/status 200 {"id": 111, "trip_id": 22, "passenger_id": 5, "seats": 3, "amount_inr": 840, "status": "completed", "created_at": "2026-12-01 09:00:00"}
W24 POST /bookings/111/cancel 400 {"detail": "Cannot cancel booking"}
W25 POST /bookings/3/cancel 200 {"id": 3, "status": "cancelled", "refund_inr": 740}
W25 POST /bookings/18/cancel 200 {"id": 18, "status": "cancelled", "refund_inr": 2034}
W25 POST /bookings/1/cancel 200 {"id": 1, "status": "cancelled", "refund_inr": 0}
W25 POST /bookings/1/cancel 400 {"detail": "Cannot cancel booking"}
W25 POST /bookings/6/cancel 200 {"id": 6, "status": "cancelled", "refund_inr": 0}
W25 POST /bookings/2/cancel 403 {"detail": "Forbidden"}
W26 GET /bookings?status=held 200 {"total": 5, "page": 1, "limit": 10, "items": [{"id": 38, "trip_id": 47, "passenger_id": 18, "seats": 2, "amount_inr": 1520, "status": "held", "created_at": "2026-12-01 08:58:00"}, {"id": 112, "trip_id": 15, "passenger_id": 5, "seats": 6, "amount_inr": 8940, "status": "held", "created_at": "2026-12-01 09:00:00"}, {"id": 113, "trip_id": 15, "passenger_id": 5, "seats": 6, "amount_inr": 8940, "status": "held", "created_at": "2026-12-01 09:00:00"}, {"id": 114, "trip_id": 15, "passenger_id": 5, "seats": 6, "amount_inr": 8940, "status": "held", "created_at": "2026-12-01 09:00:00"}, {"id": 115, "trip_id": 15, "passenger_id": 5, "seats": 6, "amount_inr": 8940, "status": "held", "created_at": "2026-12-01 09:00:00"}]}
W27 GET /bookings 200 {"total": 15, "page": 1, "limit": 10, "items": [{"id": 22, "trip_id": 44, "passenger_id": 5, "seats": 3, "amount_inr": 3510, "status": "confirmed", "created_at": "2026-11-29 19:55:00"}, {"id": 27, "trip_id": 8, "passenger_id": 5, "seats": 4, "amount_inr": 1920, "status": "confirmed", "created_at": "2026-11-30 04:09:00"}, {"id": 28, "trip_id": 28, "passenger_id": 5, "seats": 1, "amount_inr": 390, "status": "cancelled", "created_at": "2026-12-01 08:07:00"}, {"id": 35, "trip_id": 18, "passenger_id": 5, "seats": 3, "amount_inr": 3240, "status": "confirmed", "created_at": "2026-11-29 13:05:00"}, {"id": 41, "trip_id": 14, "passenger_id": 5, "seats": 3, "amount_inr": 3390, "status": "confirmed", "created_at": "2026-11-30 06:15:00"}, {"id": 62, "trip_id": 5, "passenger_id": 5, "seats": 4, "amount_inr": 1800, "status": "confirmed", "created_at": "2026-11-30 08:07:00"}, {"id": 72, "trip_id": 10, "passenger_id": 5, "seats": 4, "amount_inr": 1880, "status": "confirmed", "created_at": "2026-11-30 09:00:00"}, {"id": 82, "trip_id": 39, "passenger_id": 5, "seats": 2, "amount_inr": 2320, "status": "confirmed", "created_at": "2026-11-30 11:23:00"}, {"id": 91, "trip_id": 1, "passenger_id": 5, "seats": 4, "amount_inr": 2800, "status": "completed", "created_at": "2026-12-01 06:25:00"}, {"id": 106, "trip_id": 33, "passenger_id": 5, "seats": 1, "amount_inr": 1130, "status": "cancelled", "created_at": "2026-12-01 08:20:00"}]}
W27 GET /bookings 403 {"detail": "Forbidden"}
W27 GET /bookings 200 {"total": 115, "page": 1, "limit": 10, "items": [{"id": 1, "trip_id": 47, "passenger_id": 9, "seats": 2, "amount_inr": 1520, "status": "cancelled", "created_at": "2026-11-30 20:29:00"}, {"id": 2, "trip_id": 37, "passenger_id": 19, "seats": 1, "amount_inr": 1160, "status": "confirmed", "created_at": "2026-11-30 11:30:00"}, {"id": 3, "trip_id": 48, "passenger_id": 15, "seats": 2, "amount_inr": 1480, "status": "cancelled", "created_at": "2026-11-30 09:25:00"}, {"id": 4, "trip_id": 48, "passenger_id": 6, "seats": 1, "amount_inr": 740, "status": "cancelled", "created_at": "2026-11-29 14:09:00"}, {"id": 5, "trip_id": 40, "passenger_id": 18, "seats": 1, "amount_inr": 780, "status": "confirmed", "created_at": "2026-11-29 17:25:00"}, {"id": 6, "trip_id": 24, "passenger_id": 7, "seats": 3, "amount_inr": 1170, "status": "cancelled", "created_at": "2026-12-01 08:52:00"}, {"id": 7, "trip_id": 23, "passenger_id": 12, "seats": 2, "amount_inr": 560, "status": "confirmed", "created_at": "2026-11-30 16:13:00"}, {"id": 8, "trip_id": 39, "passenger_id": 10, "seats": 4, "amount_inr": 4640, "status": "cancelled", "created_at": "2026-12-01 08:40:00"}, {"id": 9, "trip_id": 36, "passenger_id": 8, "seats": 1, "amount_inr": 760, "status": "completed", "created_at": "2026-11-29 20:21:00"}, {"id": 10, "trip_id": 22, "passenger_id": 17, "seats": 3, "amount_inr": 840, "status": "confirmed", "created_at": "2026-11-30 18:45:00"}]}
W28 GET /operator/summary 200 {"revenue_inr": 180771, "bookings_by_status": {"cancelled": 34, "completed": 17, "confirmed": 59, "held": 5}, "busiest_route": "Bengaluru to Hyderabad", "busiest_route_seats": 45}
tampered GET /auth/me 401 {"detail": "Invalid or missing token"}
CORS http://localhost:5500 200 http://localhost:5500
CORS http://evil.test 400 None
loaded: users=20 routes=10 trips=50 bookings=110 ledger=102
C3 POST /ai/search 200 {"parsed": {"origin": "Pune", "destination": "Goa", "max_fare_inr": 800, "bus_type": null}, "total": 2, "trips": [{"id": 42, "origin": "Pune", "destination": "Goa", "operator": "Highway Kings", "departure_at": "2026-12-01 18:00:00", "bus_type": "Non-AC Seater", "fare_inr": 620, "seats_left": 41}, {"id": 43, "origin": "Pune", "destination": "Goa", "operator": "Coastline Express", "departure_at": "2026-12-02 06:15:00", "bus_type": "Non-AC Seater", "fare_inr": 610, "seats_left": 37}]}
C3 POST /ai/search 200 {"parsed": {"origin": "Mumbai", "destination": "Goa", "max_fare_inr": 1200, "bus_type": "AC Sleeper"}, "total": 0, "trips": []}
C3 POST /ai/search 200 {"parsed": {"origin": "Hyderabad", "destination": "Pune", "max_fare_inr": null, "bus_type": "Non-AC Seater"}, "total": 2, "trips": [{"id": 47, "origin": "Hyderabad", "destination": "Pune", "operator": "Highway Kings", "departure_at": "2026-12-01 18:00:00", "bus_type": "Non-AC Seater", "fare_inr": 760, "seats_left": 35}, {"id": 48, "origin": "Hyderabad", "destination": "Pune", "operator": "Coastline Express", "departure_at": "2026-12-02 06:15:00", "bus_type": "Non-AC Seater", "fare_inr": 740, "seats_left": 38}]}
C3 POST /ai/search 200 {"parsed": {"origin": "Chennai", "destination": null, "max_fare_inr": null, "bus_type": null}, "total": 4, "trips": [{"id": 7, "origin": "Chennai", "destination": "Bengaluru", "operator": "Highway Kings", "departure_at": "2026-12-01 18:00:00", "bus_type": "AC Sleeper", "fare_inr": 930, "seats_left": 25}, {"id": 8, "origin": "Chennai", "destination": "Bengaluru", "operator": "Coastline Express", "departure_at": "2026-12-02 06:15:00", "bus_type": "Non-AC Seater", "fare_inr": 480, "seats_left": 38}, {"id": 9, "origin": "Chennai", "destination": "Bengaluru", "operator": "Highway Kings", "departure_at": "2026-12-02 21:45:00", "bus_type": "Non-AC Seater", "fare_inr": 460, "seats_left": 42}, {"id": 10, "origin": "Chennai", "destination": "Bengaluru", "operator": "Coastline Express", "departure_at": "2026-12-03 10:00:00", "bus_type": "Non-AC Seater", "fare_inr": 470, "seats_left": 38}]}
C3 POST /ai/search 200 {"parsed": {"origin": null, "destination": "Bengaluru", "max_fare_inr": 600, "bus_type": null}, "total": 3, "trips": [{"id": 8, "origin": "Chennai", "destination": "Bengaluru", "operator": "Coastline Express", "departure_at": "2026-12-02 06:15:00", "bus_type": "Non-AC Seater", "fare_inr": 480, "seats_left": 38}, {"id": 9, "origin": "Chennai", "destination": "Bengaluru", "operator": "Highway Kings", "departure_at": "2026-12-02 21:45:00", "bus_type": "Non-AC Seater", "fare_inr": 460, "seats_left": 42}, {"id": 10, "origin": "Chennai", "destination": "Bengaluru", "operator": "Coastline Express", "departure_at": "2026-12-03 10:00:00", "bus_type": "Non-AC Seater", "fare_inr": 470, "seats_left": 38}]}
C3 POST /ai/search 502 {"detail": "Could not understand the trip request"}
C3 POST /ai/search 502 {"detail": "Could not understand the trip request"}
C4 GET /advisories/search?q=refund for cancelling a ticket 200 [{"id": 1, "title": "Cancellation and refund policy", "score": 0.4042}, {"id": 3, "title": "Boarding time", "score": 0.3397}, {"id": 8, "title": "Delayed departure", "score": 0.2981}]
C4 GET /advisories/search?q=luggage kg allowance 200 [{"id": 2, "title": "Luggage allowance", "score": 0.6236}, {"id": 6, "title": "Rest stops", "score": 0.2722}, {"id": 3, "title": "Boarding time", "score": 0.2265}]
C4 GET /advisories/search?q=pay seat hold within minutes 200 [{"id": 5, "title": "Seat hold timer", "score": 0.6025}, {"id": 7, "title": "Child fares", "score": 0.2683}, {"id": 3, "title": "Boarding time", "score": 0.2631}]
C4 GET /advisories/search?q=child ticket 200 [{"id": 7, "title": "Child fares", "score": 0.4243}, {"id": 3, "title": "Boarding time", "score": 0.2774}, {"id": 8, "title": "Delayed departure", "score": 0.1826}]
C2 GET /routes/1/timetable?operator_a=Coastline%20Express&operator_b=Highway%20Kings 200 [{"trip_id": 2, "operator": "Highway Kings", "departure_at": "2026-12-01 18:00:00"}, {"trip_id": 3, "operator": "Coastline Express", "departure_at": "2026-12-02 06:15:00"}, {"trip_id": 4, "operator": "Highway Kings", "departure_at": "2026-12-02 21:45:00"}, {"trip_id": 5, "operator": "Coastline Express", "departure_at": "2026-12-03 10:00:00"}]
C1 1500 [(6, 15), (15, 48), (18, 47), (20, 43)]
C1 1000 ([(0, 25), (2, 24), (23, 42), (27, 42)], 1225) ([(0, 25), (2, 24), (23, 42), (27, 42)], 50)
C1 1500 ([(0, 34), (2, 33), (17, 29), (20, 30), (20, 43), (25, 40), (35, 45), (35, 47), (42, 44), (45, 46), (46, 47)], 1225) ([(0, 34), (2, 33), (17, 29), (20, 30), (20, 43), (25, 40), (35, 45), (35, 47), (42, 44), (45, 46), (46, 47)], 50)
loaded: users=20 routes=10 trips=50 bookings=110 ledger=102
```

### Browser F1–F10 (expected, not observed)

 Run them against a freshly loaded database with the server running, in this order, and paste what you observed into the README:

| **Step** | **Action**                                                                 | **Expected**                                                                                                                   |
| -------- | -------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| F1       | open the page                                                              | 10 cards; message `40 trips found`                                                                                             |
| F2       | origin `Pune`, destination `Goa`, submit                                   | 4 cards; message `4 trips found`; the request made was `.../trips?origin=Pune&destination=Goa`; first card title `Pune to Goa` |
| F3       | max fare `abc`, then `0`, submit                                           | message `Max fare must be a positive whole number` both times; no request sent                                                 |
| F4       | clear origin and destination, max fare `600`, submit                       | message `12 trips found`; 10 cards                                                                                             |
| F5       | origin `Delhi`, others empty, submit                                       | no cards; one element with class `empty` reading `No trips found`                                                              |
| F6       | search `Pune` to `Goa` again, click a book button while signed out         | message `Please log in first`; no request sent                                                                                 |
| F7       | sign in as `diya@mail.test` with a wrong password                          | message `Wrong email or password`; nothing stored under `seatdesk_token`                                                       |
| F8       | sign in as `diya@mail.test` with `SeatDesk@2026`                           | message `Logged in as diya@mail.test`; a three-part token (two dots) is stored under `seatdesk_token`                          |
| F9       | click the book button of the first Pune → Goa card (trip 42)               | after the reload has finished, message still `Seat held: booking #111, INR 620` (not `4 trips found`)                          |
| F10      | look at that card again (message still `Seat held: booking #111, INR 620`) | its `seats left` figure went from `41` to `40`                                                                                 |


Replace expected values with your actual browser observations before submitting. Commit your work on main in at least ten meaningful commits, each with at least three words. Do not commit .env or database files.
