import os
from datetime import datetime, timezone, timedelta
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer
from db import SessionLocal
from models import User
SECRET = os.getenv('JWT_SECRET', 'seatdesk-development-only-secret-123456789')
EXPIRE = int(os.getenv('JWT_EXPIRE_MINUTES','60'))
def token(u):
    return {'access_token':jwt.encode({'sub':str(u['id']),'role':u['role'],'exp':datetime.now(timezone.utc)+timedelta(minutes=EXPIRE)},SECRET,algorithm='HS256'),'token_type':'bearer'}
bearer=HTTPBearer(auto_error=False)
def current(t=Depends(bearer)):
    try:
        payload=jwt.decode(t.credentials,SECRET,algorithms=['HS256'],options={'require':['sub','exp','role']})
        with SessionLocal() as s:
            u=s.get(User,int(payload['sub']))
            if u is None or u.role != payload['role']: raise ValueError()
            return {k:getattr(u,k) for k in ('id','email','full_name','role')}
    except (jwt.InvalidTokenError, ValueError, AttributeError, TypeError):
        raise HTTPException(401,'Invalid or missing token')
def role(u,*allowed):
    if u['role'] not in allowed: raise HTTPException(403,'Forbidden')
