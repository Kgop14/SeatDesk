from pydantic import BaseModel, Field
from typing import Literal
class Login(BaseModel):
    email:str
    password:str
class Register(Login):
    full_name:str=Field(min_length=1,max_length=100)
    password:str=Field(min_length=8)
class Hold(BaseModel):
    trip_id:int
    seats:int=Field(ge=1,le=6)
class Status(BaseModel):
    status:Literal['boarded','completed']
class TripQuery(BaseModel):
    origin:str|None=None
    destination:str|None=None
    max_fare_inr:int|None=None
    bus_type:str|None=None
class AIRequest(BaseModel):
    query:str
class UserOut(BaseModel):
    id:int
    email:str
    full_name:str
    role:str
class TripOut(BaseModel):
    id:int
    origin:str
    destination:str
    operator:str
    departure_at:str
    bus_type:str
    fare_inr:int
    seats_left:int
class BookingOut(BaseModel):
    id:int
    trip_id:int
    passenger_id:int
    seats:int
    amount_inr:int
    status:str
    created_at:str
class Page(BaseModel):
    total:int
    page:int
    limit:int
class TripPage(Page):
    items:list[TripOut]
class BookingPage(Page):
    items:list[BookingOut]
class TimetableOut(BaseModel):
    trip_id:int
    operator:str
    departure_at:str
class AIOut(BaseModel):
    parsed:TripQuery
    total:int
    trips:list[TripOut]
