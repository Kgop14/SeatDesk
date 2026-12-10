from seed_data import DESK_NOW, FMT
from datetime import datetime, timedelta
from mock_llm import mock_embed
from advisories import ADVISORIES
from db import engine
from schemas import *
from security import token, current, role
from algo import merge_sorted, cosine_similarity
from llm_client import extract_trip_query
from fastapi import BackgroundTasks
import os, sqlite3, secrets, math, time
from pathlib import Path
from contextlib import contextmanager
from datetime import timezone
import bcrypt, jwt
from fastapi import FastAPI, HTTPException, Depends, Query, Request
from fastapi.security import HTTPBearer
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import Literal

ROOT = Path(__file__).resolve().parent
app = FastAPI(title='SeatDesk API')
import os

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5500,https://seat-desk-tau.vercel.app"
        ).split(",")
        if origin.strip()
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@contextmanager
def db():
    c=engine.raw_connection(); c.driver_connection.row_factory=sqlite3.Row
    c.driver_connection.execute('PRAGMA foreign_keys=ON')
    try:
        yield c
        c.commit()
    except BaseException:
        c.rollback(); raise
    finally: c.close()
@app.middleware('http')
async def timing(request:Request,call_next):
    start=time.perf_counter(); response=await call_next(request); response.headers['X-Process-Time']=str(time.perf_counter()-start); print(request.method, request.url.path, response.status_code, response.headers['X-Process-Time']); return response
from fastapi.staticfiles import StaticFiles
app.mount('/css', StaticFiles(directory=ROOT/'web'/'css'), name='css')
app.mount('/js', StaticFiles(directory=ROOT/'web'/'js'), name='js')
@app.get('/',include_in_schema=False)
def home(): return FileResponse(ROOT/'web'/'index.html')
@app.get('/health')
def health(): return {'status':'ok'}
def notify(i):
    with (ROOT/'notifications.log').open('a',encoding='utf-8') as f: f.write(f'booking {i}: seat held\n')
def fail(status,detail): raise HTTPException(status,detail)
def one(c,sql,args=()):
    row=c.driver_connection.execute(sql,args).fetchone(); return dict(row) if row else None
def rows(c,sql,args=()): return [dict(r) for r in c.driver_connection.execute(sql,args)]
@app.post('/auth/login')
def login(b:Login):
    with db() as c: u=one(c,'SELECT * FROM users WHERE email=?',(b.email,))
    if not u or len(b.password.encode())>72 or not bcrypt.checkpw(b.password.encode(),u['password_hash'].encode()): fail(401,'Wrong email or password')
    return token(u)
@app.post('/auth/register',status_code=201)
def register(b:Register):
    if len(b.password.encode())>72: fail(422,'Password too long')
    with db() as c:
        try: i=c.driver_connection.execute('INSERT INTO users(email,full_name,role,password_hash) VALUES(?,?,?,?)',(b.email,b.full_name,'passenger',bcrypt.hashpw(b.password.encode(),bcrypt.gensalt()).decode())).lastrowid
        except sqlite3.IntegrityError: fail(400,'Email already registered')
    return token({'id':i,'role':'passenger'})
@app.get('/auth/me',response_model=UserOut)
def me(u=Depends(current)): return u
TRIP_SQL="""SELECT t.id,r.origin,r.destination,t.operator,t.departure_at,t.bus_type,t.fare_inr,t.total_seats-COALESCE((SELECT SUM(b.seats) FROM bookings b WHERE b.trip_id=t.id AND b.status!='cancelled'),0) AS seats_left FROM trips t JOIN routes r ON r.id=t.route_id"""
def search(origin=None,destination=None,bus_type=None,max_fare=None,page=1,limit=10):
    where=['t.departure_at>=?']; args=[DESK_NOW]
    for col,val in [('r.origin',origin),('r.destination',destination),('t.bus_type',bus_type)]:
        if val is not None: where.append(f'lower({col})=lower(?)'); args.append(val)
    if max_fare is not None: where.append('t.fare_inr<=?'); args.append(max_fare)
    with db() as c: result=rows(c,TRIP_SQL+' WHERE '+' AND '.join(where)+' ORDER BY t.id',args)
    return {'items':result[(page-1)*limit:page*limit],'total':len(result),'page':page,'limit':limit}
@app.get('/trips',response_model=TripPage)
def trips(origin:str|None=None,destination:str|None=None,bus_type:str|None=None,max_fare:int|None=Query(None,gt=0),page:int=Query(1,ge=1),limit:int=Query(10,ge=1,le=50)): return search(origin,destination,bus_type,max_fare,page,limit)
@app.get('/trips/{trip_id}',response_model=TripOut)
def trip(trip_id:int):
    with db() as c: t=one(c,TRIP_SQL+' WHERE t.id=?',(trip_id,))
    if not t: fail(404,'Trip not found')
    return t
@app.post('/bookings',status_code=201,response_model=BookingOut)
def hold(b:Hold, background_tasks:BackgroundTasks,u=Depends(current)):
    role(u,'passenger')
    with db() as c:
        c.driver_connection.execute('BEGIN IMMEDIATE'); t=one(c,TRIP_SQL+' WHERE t.id=?',(b.trip_id,))
        if not t: fail(404,'Trip not found')
        if t['departure_at']<DESK_NOW: fail(400,'Trip already departed')
        if t['seats_left']<b.seats: fail(400,f"Only {t['seats_left']} seats are left")
        i=c.driver_connection.execute('INSERT INTO bookings(trip_id,passenger_id,seats,amount_inr,status,created_at) VALUES(?,?,?,?,?,?)',(b.trip_id,u['id'],b.seats,b.seats*t['fare_inr'],'held',DESK_NOW)).lastrowid
        background_tasks.add_task(notify,i)
        return one(c,'SELECT * FROM bookings WHERE id=?',(i,))
@app.get('/bookings',response_model=BookingPage)
def bookings(status:str|None=None,page:int=Query(1,ge=1),limit:int=Query(10,ge=1,le=50),u=Depends(current)):
    role(u,'passenger','operator'); clauses=['1=1']; args=[]
    if u['role']=='passenger': clauses.append('passenger_id=?'); args.append(u['id'])
    if status: clauses.append('status=?'); args.append(status)
    with db() as c: result=rows(c,'SELECT * FROM bookings WHERE '+' AND '.join(clauses)+' ORDER BY id',args)
    return {'items':result[(page-1)*limit:page*limit],'total':len(result),'page':page,'limit':limit}
def booking(c,i,u,owner=True):
    b=one(c,'SELECT * FROM bookings WHERE id=?',(i,))
    if not b: fail(404,'Booking not found')
    if owner and b['passenger_id']!=u['id']: fail(403,'Forbidden')
    return b
@app.post('/bookings/{i}/pay',response_model=BookingOut)
def pay(i:int,u=Depends(current)):
    role(u,'passenger')
    with db() as c:
        c.driver_connection.execute('BEGIN IMMEDIATE'); b=booking(c,i,u)
        if b['status']!='held': fail(400,'Booking is not held')
        c.driver_connection.execute("UPDATE bookings SET status='confirmed' WHERE id=?",(i,)); c.driver_connection.execute("INSERT INTO ledger(booking_id,entry_type,amount_inr) VALUES(?,'charge',?)",(i,b['amount_inr']))
        return booking(c,i,u)
@app.patch('/bookings/{i}/status',response_model=BookingOut)
def change(i:int,b:Status,u=Depends(current)):
    role(u,'operator','conductor')
    with db() as c:
        c.driver_connection.execute('BEGIN IMMEDIATE'); old=booking(c,i,u,False)
        if {'confirmed':'boarded','boarded':'completed'}.get(old['status'])!=b.status: fail(400,'Invalid transition')
        c.driver_connection.execute('UPDATE bookings SET status=? WHERE id=?',(b.status,i)); return booking(c,i,u,False)
@app.post('/bookings/{i}/cancel')
def cancel(i:int,u=Depends(current)):
    role(u,'passenger')
    with db() as c:
        c.driver_connection.execute('BEGIN IMMEDIATE'); b=booking(c,i,u)
        if b['status'] not in ('held','confirmed'): fail(400,'Cannot cancel booking')
        t=one(c,'SELECT departure_at FROM trips WHERE id=?',(b['trip_id'],)); h=(datetime.fromisoformat(t['departure_at'])-datetime.fromisoformat(DESK_NOW)).total_seconds()/3600
        refund=b['amount_inr']*(90 if h>=24 else 50 if h>=12 else 0)//100 if b['status']=='confirmed' else 0
        if refund: c.driver_connection.execute("INSERT INTO ledger(booking_id,entry_type,amount_inr) VALUES(?,'refund',?)",(i,refund))
        c.driver_connection.execute("UPDATE bookings SET status='cancelled' WHERE id=?",(i,)); return {'id':i,'status':'cancelled','refund_inr':refund}
@app.get('/operator/summary')
def summary(u=Depends(current)):
    role(u,'operator')
    with db() as c:
        revenue=c.driver_connection.execute("SELECT COALESCE(SUM(CASE WHEN entry_type='charge' THEN amount_inr ELSE -amount_inr END),0) FROM ledger").fetchone()[0]
        counts=dict(c.driver_connection.execute('SELECT status,count(*) FROM bookings GROUP BY status').fetchall()); r=one(c,"SELECT r.origin||' to '||r.destination AS route,SUM(b.seats) AS seats FROM bookings b JOIN trips t ON t.id=b.trip_id JOIN routes r ON r.id=t.route_id WHERE b.status!='cancelled' GROUP BY r.id ORDER BY seats DESC,r.id LIMIT 1")
    return {'revenue_inr':revenue,'bookings_by_status':counts,'busiest_route':r['route'] if r else '', 'busiest_route_seats':r['seats'] if r else 0}
@app.post('/operator/release-stale-holds')
def release(u=Depends(current)):
    role(u,'operator'); cutoff=(datetime.fromisoformat(DESK_NOW)-timedelta(minutes=15)).strftime(FMT)
    with db() as c:
        c.driver_connection.execute('BEGIN IMMEDIATE'); ids=[r[0] for r in c.driver_connection.execute("SELECT id FROM bookings WHERE status='held' AND created_at<? ORDER BY id",(cutoff,))]; c.driver_connection.execute("UPDATE bookings SET status='cancelled' WHERE status='held' AND created_at<?",(cutoff,))
    return {'released':len(ids),'booking_ids':ids}
@app.get('/routes/{route_id}/timetable',response_model=list[TimetableOut])
def timetable(route_id:int,operator_a:str,operator_b:str):
    with db() as c:
        if not one(c,'SELECT id FROM routes WHERE id=?',(route_id,)): fail(404,'Route not found')
        sql='SELECT id AS trip_id,operator,departure_at FROM trips WHERE route_id=? AND operator=? AND departure_at>=? ORDER BY departure_at,id'
        return merge_sorted(rows(c,sql,(route_id,operator_a,DESK_NOW)),rows(c,sql,(route_id,operator_b,DESK_NOW)),key=lambda x:x['departure_at'])
@app.post('/ai/search',response_model=AIOut)
def ai(b:AIRequest):
    try: p=extract_trip_query(b.query)
    except Exception: fail(502,'Could not understand the trip request')
    r=search(p.origin,p.destination,p.bus_type,p.max_fare_inr,limit=5); return {'parsed':p.model_dump(),'total':r['total'],'trips':r['items']}
@app.get('/advisories/search')
def advisories(q:str=Query(min_length=3),top_k:int=Query(3,ge=1,le=8)):
    v=mock_embed(q); result=[{'id':a['id'],'title':a['title'],'score':round(cosine_similarity(v,mock_embed(a['title']+' '+a['text'])),4)} for a in ADVISORIES]; return sorted(result,key=lambda a:(-a['score'],a['id']))[:top_k]
if __name__=='__main__':
    import uvicorn
    uvicorn.run(app,host='127.0.0.1',port=8000)
