# Created and owned by Shoukhin.
import json,re,math
from pathlib import Path
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}",x):raise ValueError("invalid identifier")
    return x
def num(x,lo=0,hi=2**64-1):
    if isinstance(x,str) and re.fullmatch(r"[0-9]{1,20}",x):x=int(x)
    if type(x) is not int or not lo<=x<=hi:raise ValueError("invalid integer")
    return x
def text(x,limit=2000):
    if not isinstance(x,str) or not x.strip() or len(x)>limit or "\x00" in x:raise ValueError("invalid text")
    return x
def rows(x,limit=1000):
    if not isinstance(x,list) or len(x)>limit:raise ValueError("invalid list")
    return x
import http.client,ssl,os,base64
from urllib.parse import urlsplit,urlencode
def get(url,path,authorization=None):
    p=urlsplit(url)
    if not isinstance(url,str) or len(url)>1000 or any(ord(c)<=32 or ord(c)==127 for c in url) or "\\" in url or p.scheme!="https" or not p.hostname or p.username is not None or p.password is not None or p.path not in ("","/") or p.query or p.fragment:raise ValueError("HTTPS root origin required")
    headers={"Accept":"application/json","Accept-Encoding":"identity","Connection":"close"}
    if authorization:
        if len(authorization)>8192 or not authorization.isascii() or any(ord(c)<32 or ord(c)==127 for c in authorization):raise ValueError("invalid authorization")
        headers["Authorization"]=authorization
    c=http.client.HTTPSConnection(p.hostname,p.port or 443,timeout=10,context=ssl.create_default_context())
    try:
        c.request("GET",path,headers=headers);r=c.getresponse()
        if r.status!=200 or r.getheader("Content-Encoding","identity").lower()!="identity":raise ValueError("request refused")
        b=r.read(2097153)
        if len(b)>2097152:raise ValueError("response limit")
        return json.loads(b.decode("utf-8"))
    finally:c.close()
def router_auth():
    u=os.environ.get("ROUTEROS_USER");p=os.environ.get("ROUTEROS_PASSWORD")
    if not u or p is None or ":" in u or len(u)+len(p)>4096:raise ValueError("read-only credentials required")
    return "Basic "+base64.b64encode((u+":"+p).encode()).decode()
def run(d):
    dt=num(d["interval_ms"],1,3600000);out=[];seen=set()
    for x in rows(d["lanes"],32):
        i=ident(x["id"]);w=num(x["weight"],1,100000)
        if i in seen:raise ValueError("duplicate lane")
        seen.add(i);a,b,c,e=(num(x[k]) for k in ("before_rx","after_rx","before_tx","after_tx"))
        out.append({"id":i,"weight":w,"rx":b-a if b>=a else None,"tx":e-c if e>=c else None})
    if not out:raise ValueError("lanes required")
    valid=all(x["rx"] is not None and x["tx"] is not None for x in out);total=sum(x["rx"]+x["tx"] for x in out) if valid else None;weights=sum(x["weight"] for x in out)
    result=[]
    for x in out:
        rx,tx=x["rx"],x["tx"]
        result.append({"id":x["id"],"rx_mbps":None if rx is None else rx*0.008/dt,"tx_mbps":None if tx is None else tx*0.008/dt,"observed_share":(rx+tx)/total if valid and total else None,"expected_share":x["weight"]/weights})
    return {"comparable":valid and bool(total),"lanes":result}
def collect(url,d):
    raw=get(url,"/rest/interface",router_auth());interfaces={}
    for x in rows(raw,1000):
        n=text(x["name"],128)
        if n in interfaces:raise ValueError("duplicate interface")
        interfaces[n]=x
    out=[];seen=set();physical=set()
    for x in rows(d["mapping"],32):
        i=ident(x["id"]);n=text(x["interface"],128)
        if i in seen or n in physical:raise ValueError("duplicate lane")
        seen.add(i);physical.add(n);r=interfaces[n]
        out.append({"id":i,"rx":num(r["rx-byte"]),"tx":num(r["tx-byte"])})
    import time
    return {"at_ms":time.time_ns()//1000000,"lanes":out}
