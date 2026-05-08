import requests
import sys,os
from fastapi import FastAPI,HTTPException,Query
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime

sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..'))
from logging_middleware import Log,init as log_init

BASE_URL= "http://4.224.186.213/evaluation-service"
TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJNYXBDbGFpbXMiOnsiYXVkIjoiaHR0cDovLzIwLjI0NC41Ni4xNDQvZXZhbHVhdGlvbi1zZXJ2aWNlIiwiZW1haWwiOiJwcmF0aGVlcC5hZDIzQGJpdHNhdGh5LmFjLmluIiwiZXhwIjoxNzc4MjM1Njg2LCJpYXQiOjE3NzgyMzQ3ODYsImlzcyI6IkFmZm9yZCBNZWRpY2FsIFRlY2hub2xvZ2llcyBQcml2YXRlIExpbWl0ZWQiLCJqdGkiOiIwYzRkZjY0OC03YjM2LTQ1Y2UtYWJkNi1iM2ZiYThjOWFiMzgiLCJsb2NhbGUiOiJlbi1JTiIsIm5hbWUiOiJwcmF0aGVlcC5zIiwic3ViIjoiOGEwYTQ1YjItMTU1OC00YzkyLTgzY2QtNjhmY2I2YTA3ZTA5In0sImVtYWlsIjoicHJhdGhlZXAuYWQyM0BiaXRzYXRoeS5hYy5pbiIsIm5hbWUiOiJwcmF0aGVlcC5zIiwicm9sbE5vIjoiNzM3NjIzMmFkMjE2IiwiYWNjZXNzQ29kZSI6InVLYUpmbSIsImNsaWVudElEIjoiOGEwYTQ1YjItMTU1OC00YzkyLTgzY2QtNjhmY2I2YTA3ZTA5IiwiY2xpZW50U2VjcmV0IjoicXRQQ2pBR2JHTXNQYUF2VSJ9.dciHbOoOgIYGe3AlFibhOGI6bLsleQYXGBPmqfcefWY"

log_init (TOKEN)

AUTH_HEADERS  ={"Authorization":"Bearer "+TOKEN,"Content-Type":"application/json"}
TYPE_WEIGHT= {"Placement":3,"Result":2,"Event":1}

app=FastAPI( title= "campus notifications")
app.add_middleware(
    CORSMiddleware,
    allow_origins = ["*"],
    allow_methods=["*"],
    allow_headers=  ["*"]
    )


@app.get("/")
def root():
    return {"service":"campus notification api","status":"running"}

def score_notification(n):
    type_score= TYPE_WEIGHT.get(n.get("Type","Event"),1)
    try:
        ts =datetime.fromisoformat(n["Timestamp"].replace("Z","+00:00"))
        recency =ts.timestamp()/1_000_000_000
    except Exception:
        recency= 0
    return (type_score*10)+recency

@app.get("/health")
def health():
    Log("backend","debug","route","health check")
    return {"status":"ok"}


def fetch_notifications():
    Log("backend","info","service","fetching notifications")
    try:
        resp=requests.get(
            BASE_URL+"/notifications", 
            headers=AUTH_HEADERS,
            timeout=8
            )
        if resp.status_code!=200:
            Log("backend","error","service","api gave "+str(resp.status_code))
            raise HTTPException( 
                status_code=502,
                detail= " failed to fetch notifications"
                )
        data=resp.json()
        notifs=data.get("notifications",[])
        Log("backend","debug","service",f"got {len(notifs)} notifications")
        return notifs
    except HTTPException:
        raise 
    except Exception as err:
        Log("backend","fatal"," service","something  crashed: "+str(err))
        raise HTTPException(
            status_code=500,
            detail="something went wrong"
            )
 
@app.get("/notifications")
def get_all():
    Log("backend","info","route","all notifs endpoint")
    notifs=fetch_notifications()
    return {"notifications":notifs,"count":len(notifs)}


@app.get("/notifications/priority")
def get_priority_inbox(
    top_n:int=Query(
        default  =10,
        ge=1,
        le= 100
        )):
    Log("backend","info","route",f"priority inbox top_n={top_n}")
    notifs= fetch_notifications() 
    if not notifs:
        Log("backend","warn","route","no notifs came back")
        return {"notifications":[]} 
    scored  =[]
    for n in notifs:
        s= score_notification(n)
        scored.append((s,n))
    scored.sort(
        key = lambda x:x[0],
        reverse= True 
        )
    result  =[item[1] for item in scored[:top_n]] 
    Log("backend","info ","route ",f"returning {len(result)} notifications")
    return {"total_fetched":len(notifs),"top_n": top_n,"notifications":result} 