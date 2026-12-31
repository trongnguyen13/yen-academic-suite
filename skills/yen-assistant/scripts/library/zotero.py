"""Zotero Local API v3 transport. No discovery of other libraries or writes."""
import http.client
import json
import re
from unicodedata import normalize,combining

MAX_PAGE = 4 * 1024 * 1024
MAX_ITEMS = 5000
PAGE = 50
KEY = r"[A-Z0-9]{8}"
class Stop(ValueError):
    """Only fixed reason codes may cross the connector boundary."""

def require(value, code="malformed"):
    if not value:
        raise Stop(code)

def fold(value):
    s=normalize("NFD",value.casefold().replace("đ","d"))
    return " ".join("".join(c for c in s if not combining(c)).split())

def distinct(pairs):
    obj={}
    for k,v in pairs:
        require(k not in obj)
        obj[k]=v
    return obj

class LocalHTTP:
    """Not enabled by the demo. Integration tests substitute an ephemeral loopback port."""
    port=23119
    def get(self,path,server):
        require(re.fullmatch(r"/api/users/0/collections/[A-Z0-9]{8}/items/top\?format=json&include=data&limit=50&start=[0-9]+",path))
        require(re.fullmatch("[A-Za-z0-9_-]{4,128}",server))
        conn=http.client.HTTPConnection("127.0.0.1",self.port,timeout=4)
        try:
            conn.request("GET",path,headers={"Zotero-API-Version":"3","Zotero-Server-ID":server,
                                             "Accept":"application/json","Host":"localhost:"+str(self.port)})
            res=conn.getresponse()
            require(res.status==200,"access_denied" if res.status in (401,403) else "http_failure")
            require(res.getheader("Content-Type","").split(";")[0].lower()=="application/json","not_json")
            data=res.read(MAX_PAGE+1)
            require(len(data)<=MAX_PAGE,"oversize")
            hdr={k:res.getheader(k) for k in ("Total-Results","Last-Modified-Version","Zotero-Server-ID","Zotero-API-Version")}
            return hdr,json.loads(data.decode("utf-8"),object_pairs_hook=distinct)
        except Stop:
            raise
        except (OSError,ValueError,RecursionError,http.client.HTTPException):
            raise Stop("transport_failure") from None
        finally:
            conn.close()

def pull(get,collection,server,authorize):
    require(re.fullmatch(KEY,collection))
    start=0
    seen=set()
    marker=None
    rows=[]
    while True:
        authorize()
        path=f"/api/users/0/collections/{collection}/items/top?format=json&include=data&limit={PAGE}&start={start}"
        hdr,page=get(path,server)
        authorize()
        require(hdr.get("Zotero-API-Version")=="3" and hdr.get("Zotero-Server-ID")==server,"wrong_instance")
        numbers=[hdr.get(k) for k in ("Total-Results","Last-Modified-Version")]
        require(all(isinstance(x,str) and re.fullmatch("[0-9]{1,15}",x) for x in numbers),"missing_version")
        total,version=map(int,numbers)
        require(total<=MAX_ITEMS,"collection_too_large")
        require(marker is None or marker==(total,version),"changed_mid_pull")
        marker=(total,version)
        require(isinstance(page,list) and len(page)==min(PAGE,total-start),"page_incomplete")
        for item in page:
            require(isinstance(item,dict))
            key=item.get("key")
            require(isinstance(key,str) and re.fullmatch(KEY,key) and key not in seen,"duplicate_or_bad_key")
            seen.add(key)
            data=item.get("data")
            require(isinstance(data,dict) and data.get("key")==key and type(item.get("version")) is int
                    and type(data.get("version")) is int and item["version"]==data["version"]
                    and 0<=item["version"]<=version,"wrong_version")
            require(isinstance(data.get("collections"),list) and collection in data["collections"]
                    and not data.get("parentItem") and not data.get("deleted"),"wrong_scope")
            require(isinstance(data.get("itemType"),str) and data["itemType"],"missing_type")
            if data["itemType"] not in {"note","attachment","annotation"}:
                rows.append(project(data))
        start+=len(page)
        if start==total:
            return version,rows,total-len(rows)

def field(data,key,limit=512):
    v=data.get(key)
    if v is None:return None
    require(isinstance(v,str) and len(v)<=limit)
    v=normalize("NFC"," ".join(v.split()))
    require(not any(ord(c)<32 for c in v))
    return v or None

def project(data):
    creators=data.get("creators",[])
    require(isinstance(creators,list) and len(creators)<=500)
    authors=[]
    for person in creators:
        require(isinstance(person,dict))
        if person.get("creatorType")!="author":continue
        name=field(person,"name")
        family,given=field(person,"lastName"),field(person,"firstName")
        if name or family or given:
            authors.append(dict(name=name,family=family,given=given))
    date=field(data,"date",120)
    years=set(re.findall(r"(?<!\d)(?:1[5-9]|20|21)\d{2}(?!\d)",date or ""))
    lang=field(data,"language",80)
    normalized={"vietnamese":"vi","tieng viet":"vi","vi-vn":"vi","english":"en","en-us":"en","en-gb":"en"}.get(fold(lang or ""),lang)
    if normalized and not re.fullmatch("[a-zA-Z]{2,3}(-[a-zA-Z0-9]{2,8})*",normalized):normalized=None
    raw=field(data,"DOI",255)
    doi=re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)","",raw or "",flags=re.I).lower()
    if not re.fullmatch(r"10\.\d{4,9}/[^\s<>]+",doi):doi=None
    return dict(item_key=data["key"],item_version=data["version"],kind=field(data,"itemType",48),
                title=field(data,"title",2000),authors=authors or None,date_raw=date,
                year=int(next(iter(years))) if len(years)==1 else None,language_raw=lang,
                language=normalized.lower() if normalized else None,doi_raw=raw,doi=doi,
                publication=field(data,"publicationTitle"),publisher=field(data,"publisher"),
                volume=field(data,"volume",100),issue=field(data,"issue",100),pages=field(data,"pages",120),
                access="metadata",verification="unverified",study=None)
