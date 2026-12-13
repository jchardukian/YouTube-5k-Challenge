"""Sentinel-2 L2A true-colour mosaic from the public AWS COG bucket (Copernicus data, free with attribution).
usage: s2mosaic.py out.png lon0 lon1 lat0 lat1 res_deg [years]"""
import sys, json, re, urllib.request, concurrent.futures as cf, numpy as np, mgrs, rasterio
from rasterio.vrt import WarpedVRT
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from PIL import Image
B="https://sentinel-cogs.s3.us-west-2.amazonaws.com"
out,lon0,lon1,lat0,lat1,res=sys.argv[1],*map(float,sys.argv[2:7])
years=sys.argv[7].split(",") if len(sys.argv)>7 else ["2022","2021","2020","2024"]
M=mgrs.MGRS()
def get(u):
    for i in range(4):
        try: return urllib.request.urlopen(u,timeout=60).read()
        except Exception as e: err=e
    raise err
tiles=set()
for la in np.arange(lat0-0.3,lat1+0.3,0.25):
    for lo in np.arange(lon0-0.3,lon1+0.3,0.25):
        tiles.add(M.toMGRS(la,lo,MGRSPrecision=0))
print(len(tiles),"tiles",flush=True)
NCAND=int(__import__('os').environ.get('NCAND','6'))
def haze(url):
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",GDAL_HTTP_MAX_RETRY="4"):
        with rasterio.open(url) as src:
            a=src.read(out_shape=(3,96,96),resampling=Resampling.average).astype(float)
    valid=a.sum(0)>0
    if valid.mean()<0.3: return 999,valid.mean()
    dc=a.min(0)[valid]  # dark channel: high = haze/cloud/smoke
    return float(np.percentile(dc,50)+0.5*np.percentile(dc,90)),valid.mean()
def best(t):
    z,band,sq=t[:2],t[2],t[3:]
    cands=[]
    for y in years:
        for m in ("8","9","7","6"):
            try: x=get(f"{B}/?list-type=2&prefix=sentinel-s2-l2a-cogs/{int(z)}/{band}/{sq}/{y}/{m}/&delimiter=/").decode()
            except Exception: continue
            for p in re.findall(r"<Prefix>([^<]*_L2A/)</Prefix>",x):
                sid=p.rstrip('/').split('/')[-1]
                try: j=json.loads(get(f"{B}/{p}{sid}.json"))
                except Exception: continue
                pr=j["properties"]; cc=pr.get("eo:cloud_cover",100); nd=pr.get("s2:nodata_pixel_percentage",0)
                if cc<8: cands.append([cc,nd,f"{B}/{p}TCI.tif",sid])
        if len(cands)>=NCAND*2: break
    cands.sort(key=lambda c:c[0]+0.2*c[1]); cands=cands[:NCAND*2]
    scored=[]
    for c in cands:
        try: h,v=haze(c[2])
        except Exception: continue
        scored.append((h+ (1-v)*40, c[0], c[1], c[2], c[3]))
    scored.sort(); return t,scored[:4]
W=int(round((lon1-lon0)/res)); H=int(round((lat1-lat0)/res))
tr=from_origin(lon0,lat1,res,res)
acc=np.zeros((H,W,3),np.uint8); filled=np.zeros((H,W),bool)
picks=[]
with cf.ThreadPoolExecutor(16) as ex:
    for i,r in enumerate(ex.map(best,sorted(tiles))):
        picks.append(r)
        if i%20==0: print("picked",i,flush=True)
from rasterio.warp import transform_bounds
from rasterio.windows import Window
def read_tile(item):
    t,cs=item; outs=[]; win=None
    for c in cs[:4]:
        try:
            with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",GDAL_HTTP_MAX_RETRY="4",GDAL_HTTP_RETRY_DELAY="2"):
                with rasterio.open(c[3]) as src:
                    l,b_,r,tp=transform_bounds(src.crs,"EPSG:4326",*src.bounds)
                    c0=max(0,int((l-lon0)/res)-2); c1=min(W,int((r-lon0)/res)+2); r0=max(0,int((lat1-tp)/res)-2); r1=min(H,int((lat1-b_)/res)+2)
                    if c1<=c0 or r1<=r0: return None
                    win=(r0,r1,c0,c1)
                    with WarpedVRT(src,crs="EPSG:4326",transform=tr,width=W,height=H,resampling=Resampling.average) as v:
                        outs.append(v.read(window=Window(c0,r0,c1-c0,r1-r0)).transpose(1,2,0))
        except Exception as e:
            print("read fail",c[4],e,flush=True)
    if not outs: return None
    A=np.stack(outs).astype(np.float32); valid=A.sum(3)>0; A[~valid]=np.nan
    with np.errstate(all="ignore"): med=np.nanmedian(A,axis=0)
    return win,np.nan_to_num(med).astype(np.uint8),valid.any(0)
done=0
with cf.ThreadPoolExecutor(8) as ex:
    for r in ex.map(read_tile,picks):
        done+=1
        if done%20==0: print("read",done,flush=True)
        if r is None: continue
        (r0,r1,c0,c1),img,v=r
        sub=filled[r0:r1,c0:c1]; ok=v&~sub
        acc[r0:r1,c0:c1][ok]=img[ok]; sub|=ok
print("coverage",filled.mean().round(3),flush=True)
Image.fromarray(acc).save(out)
json.dump({"bbox":[lon0,lon1,lat0,lat1],"res":res,"scenes":[c[4] for t,cs in picks for c in cs[:4]],
 "credit":"Contains modified Copernicus Sentinel data 2022-2024"},open(out+".json","w"))
