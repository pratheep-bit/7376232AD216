import requests 

BASE_URL="http://4.224.186.213/evaluation-service"
_tok=None

def init(token) :
    global _tok
    _tok=token 

VALID_STACKS=["backend","frontend"]
VALID_LEVELS =["debug","info", " warn"," error","fatal "]

_be_packages=["cache","controller","cron_job", "db","domain","handler","repository","route ","service"]
_fe_packages =["api", "component","hook","page", "state","style"]
_shared_packages= ["auth","config","middleware", "utils"]

def _valid_pkg(stack, package):
    if package in _shared_packages: 
        return True
    if stack=="backend" and package in _be_packages:
        return True
    if stack=="frontend" and package in _fe_packages:
        return True
    return False


def Log(stack, level, package, msg):
    if stack not in VALID_STACKS : 
        print(f"[logger] bad stack value: {stack}")
        return None
    if level not in VALID_LEVELS :
        print(f"[logger] bad level: {level}")
        return None 
    if not _valid_pkg(stack, package): 
        print(f"[logger] invalid package '{package}' for stack '{stack}'")
        return None
 
    if _tok is None: 
        print("[logger] token not set call init() first")
        return None 

    headers = { 
      "Authorization":"Bearer "+ _tok, 
        "Content-Type":"application/json"
    } 

    payload = {
        "stack": stack,
        "level": level, 
      "package": package, 
        "message": msg
    }

    try: 
        resp=requests.post(
            BASE_URL +"/logs",
            json=payload,
            headers=headers,
            timeout=5)
        
        if resp.status_code== 200 : 
            data =resp.json()
            return data.get("logID")
        else : 
            print("Logs API response:")
            print("Status code :",resp.status_code)
            print ("Response data:",resp.text)
            return None
    except requests.exceptions.Timeout :
        print("[logger] request timed out")
        return None  
    except Exception as err:
        print("[logger] failed tosend log:", err)
        return None 