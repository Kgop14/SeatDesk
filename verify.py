"""Destructive local verification: resets the configured database."""
from fastapi.testclient import TestClient
from main import app
from load_seed import load
from db import engine
from seed_data import build, DEMO_PASSWORD
from algo import *
from pathlib import Path
import json

def run():
    load(); load()
    with engine.connect() as c:
        for q in Path('sql/reports.sql').read_text().split(';'):
            if q.strip(): print(q.splitlines()[0:2], c.exec_driver_sql(q).fetchall())
    with TestClient(app) as c:
        def req(label,method,path,status,who=None,body=None,headers=None):
            h=dict(headers or {})
            if who: h['Authorization']='Bearer '+tokens[who]
            r=c.request(method,path,json=body,headers=h); assert r.status_code==status,(label,r.status_code,r.text)
            d=r.json() if r.headers.get('content-type','').startswith('application/json') else r.text
            safe={k:('<redacted>' if k=='access_token' else v) for k,v in d.items()} if isinstance(d,dict) else d
            print(label,method,path,status,json.dumps(safe)); return d
        tokens={}
        for name in ['aarav','diya','dev','ishaan','rohan','kabir','ops.manager','conductor.one']:
            email=name+('@seatdesk.test' if '.' in name else '@mail.test'); tokens[name]=req('login','POST','/auth/login',200,body={'email':email,'password':DEMO_PASSWORD})['access_token']
        def get(l,p,s=200,u=None): return req(l,'GET',p,s,u)
        def post(l,p,s=200,u=None,b=None): return req(l,'POST',p,s,u,b)
        get('W01','/health'); post('W02','/auth/login',401,b={'email':'aarav@mail.test','password':'wrong'}); get('W03','/auth/me',200,'aarav'); get('W04','/auth/me',401)
        b={'email':'new.user@mail.test','password':'Passw0rd!','full_name':'New User'}; post('W05','/auth/register',201,b=b); post('W06','/auth/register',400,b=b); post('W07','/auth/register',422,b={**b,'password':'short'})
        for l,p in [('W08',''),('W09','?origin=Pune&destination=Goa'),('W10','?max_fare=600'),('W11','?origin=pune&destination=goa&max_fare=800'),('W12','?page=2&limit=15')]: get(l,'/trips'+p)
        get('W13','/trips?max_fare=0',422); get('W13','/trips?limit=51',422); get('W14','/trips/22'); get('W14','/trips/999',404)
        op='ops.manager'; a='aarav'; get('W15','/operator/summary',403,a); get('W16','/operator/summary',200,op); post('W17','/operator/release-stale-holds',200,op); post('W17','/operator/release-stale-holds',200,op); get('W18','/operator/summary',200,op)
        post('W19','/bookings',201,a,{'trip_id':22,'seats':3}); get('W19','/trips/22'); assert 'booking 111:' in Path('notifications.log').read_text()
        for t,n,s,u in [(22,0,422,a),(22,7,422,a),(999,1,404,a),(1,1,400,a),(22,1,403,op),(22,1,401,None)]: post('W20','/bookings',s,u,{'trip_id':t,'seats':n})
        for _ in range(4): post('W21','/bookings',201,a,{'trip_id':15,'seats':6})
        get('W21','/trips/15'); post('W21','/bookings',400,a,{'trip_id':15,'seats':1})
        for u,s in [('diya',403),(a,200),(a,400)]: post('W22','/bookings/111/pay',s,u)
        get('W23','/operator/summary',200,op)
        for u,v,s in [(a,'boarded',403),('conductor.one','completed',400),('conductor.one','held',422),('conductor.one','boarded',200),('conductor.one','boarded',400),('conductor.one','completed',200)]: req('W24','PATCH','/bookings/111/status',s,u,{'status':v})
        post('W24','/bookings/111/cancel',400,a)
        for i,u,s in [(3,'dev',200),(18,'ishaan',200),(1,'rohan',200),(1,'rohan',400),(6,'kabir',200),(2,'rohan',403)]: post('W25',f'/bookings/{i}/cancel',s,u)
        get('W26','/bookings?status=held',200,op); get('W27','/bookings',200,a); get('W27','/bookings',403,'conductor.one'); get('W27','/bookings',200,op); d=get('W28','/operator/summary',200,op); assert d['revenue_inr']==180771
        req('tampered','GET','/auth/me',401,headers={'Authorization':'Bearer '+tokens[a]+'x'})
        for origin,status in [('http://localhost:5500',200),('http://evil.test',400)]:
            r=c.options('/bookings',headers={'Origin':origin,'Access-Control-Request-Method':'POST'}); assert r.status_code==status; print('CORS',origin,status,r.headers.get('access-control-allow-origin'))
        load()
        for q in ['Pune to Goa under 800','I need an AC sleeper from Mumbai to Goa below INR 1,200','non ac bus Hyderabad to Pune','anything leaving Chennai','cheap bus to Bengaluru within 600 rupees','hello there','Delhi to Jaipur under 500']: post('C3','/ai/search',502 if q.startswith(('hello','Delhi')) else 200,b={'query':q})
        for q in ['refund for cancelling a ticket','luggage kg allowance','pay seat hold within minutes','child ticket']: get('C4','/advisories/search?q='+q)
        get('C2','/routes/1/timetable?operator_a=Coastline%20Express&operator_b=Highway%20Kings')
        data=build(); fares=[t['fare_inr'] for t in data['trips']]; print('C1',second_highest_fare(fares),duplicate_bookings(data['bookings']));
        for budget in [1000,1500]: print('C1',budget,pairs_for_budget_nested(fares,budget),pairs_for_budget_hashed(fares,budget))
    load()
if __name__=='__main__': run()
