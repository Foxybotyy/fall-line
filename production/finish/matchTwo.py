"""Check final decoded frame order against source events and validate POV stereo cue timing."""
from pathlib import Path
import sys,subprocess as sp,os,json,wave
os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np
from scipy.signal import correlate,correlation_lags
from printTwo import vf
from pilotReelQ import TAKES
from auditQ import verify_png
import csv
W,H=240,100
def read(inp,frames,precede=""):
 # Use luma to make the match insensitive to subsampling.
 filters=precede+'scale=%d:%d:flags=area:out_range=full,format=gray'%(W,H)
 args=['ffmpeg','-xerror','-nostdin','-v','error','-threads','3','-filter_threads','2']+inp+['-an','-sn','-vf',filters,'-fps_mode','passthrough','-frames:v',str(frames),'-threads:v','1','-pix_fmt','gray','-f','rawvideo','-']
 b=sp.check_output(args)
 assert len(b)==W*H*frames,(len(b)//W//H,frames)
 return np.frombuffer(b,dtype='uint8').reshape((frames,W*H))
def rates(raw,projected,fade,tag):
 n=len(projected)
 def corr(a,b):
  a=a.astype(np.float32);b=b.astype(np.float32)
  a-=a.mean();b-=b.mean()
  return np.sum(a*b)/(np.linalg.norm(a)*np.linalg.norm(b)+1e-7)
 rows=[];suspects=[]
 for i,u in enumerate(projected):
  a=raw[i]
  err=float(np.mean(np.abs(u.astype(np.int16)-a)))
  if i<n-fade:
   first=max(0,i-2);last=min(i+3,n)
   values=[corr(u,x)for x in raw[first:last]]
   c=values[i-first]
   other=first+int(np.argmax(values))
   gap=float(max(values)-c)
   if gap>.005 or c<.90:suspects.append((i+1,other+1,round(float(c),4),round(gap,4)))
  else:c=0;other=i;gap=0
  rows.append((i+1,err,float(c),other+1,gap))
 data=np.array(rows[:n-fade])
 print(tag,n,'median / 95th pct abs luma error',np.round(np.percentile(data[:,1],[50,95]),3),'min / median correspondence',np.round(np.percentile(data[:,2],[0,50]),5))
 print('Check exposures',len(suspects),suspects[:10],flush=True)
 with open(tag+'MatchQ.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow(('Frame','MeanAbsDiff','Correlation','BestNeighbour','Gap'));w.writerows(rows)
 if tag in ('pilot','review','review60'):assert len(suspects)==0
def audio(movie,stem,n,starts):
 def stream(x):
  return np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(x),'-map','0:a:0','-f','f32le','-ar','48000','-ac','2','-']),dtype='<f4').reshape(-1,2)
 a=stream(movie)[:n*2000];b=stream(stem)
 assert len(a)==len(b)==n*2000
 print('L/R stereo',np.round([np.corrcoef(u,v)[0,1]for u,v in zip(a.T,b.T)],6),'peak',round(20*np.log10(np.max(np.abs(a))),2),'dBFS')
 for k in starts:
  lo=max(0,int(k*2000)-8000);hi=min((k+6)*2000,n*2000)
  u=a[lo:hi].mean(1);v=b[lo:hi].mean(1)
  d=correlate(u,v,mode='full',method='fft')
  dt=correlation_lags(len(u),len(v))[np.argmax(d)]
  r=np.max(d)/(np.linalg.norm(u)*np.linalg.norm(v))
  print('Cue',k+1,'lag',dt,'correlation',round(r,5))
  assert abs(dt)<=1 and r>.958
def main(tag):
 if tag=='pilot':
  film=Path('Fall Line - Pilot POV.mp4');n=212
  seen=set()
  for folder,first,last,title in TAKES:
   for i in range(first,last+1):
    src=Path(folder)/('%04d.png'%i)
    h=verify_png(src,(1280,536,8,2))
    assert h not in seen,src
    seen.add(h)
  assert len(seen)==n
  orig=read(['-f','concat','-safe','0','-i','pilotreel.ffconcat'],n, 'settb=1/24,setpts=N,'+vf(False)+',fade=out:206:5,')
  actual=read(['-i',str(film)],n)
  starts=[0,54,108,145,177,204]
  repeated=np.flatnonzero(np.all(actual[1:]==actual[:-1],axis=1))
  print('Adjacent identical views',repeated)
  assert not len(repeated)
  rates(orig,actual,5,tag)
  audio(film,'helmetQ.wav',n,starts)
  pts=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts,flags:stream=time_base','-of','json',str(film)]))
  assert pts['streams'][0]['time_base']=='1/24000'
  ticks=sorted(pts['packets'],key=lambda p:p['pts'])
  assert len(ticks)==n and all(a['pts']==1000*i for i,a in enumerate(ticks))
  assert all('K' in ticks[i]['flags'] for i in (0,108,145,177))
  print('Film cadence and all four cuts passed.')
  return
 assert tag in ('review','sdr','pq')
 movie={'review':'Review','sdr':'2K','pq':'2K HDR'}[tag]
 n=1440
 if tag=='review':
  raw=read(['-framerate','24','-start_number','1','-i','review60/%04d.png'],n,vf(False)+',')
 else:
  raw=read(['-i','Fall Line - 60s Review.mp4'],n)
 actual=read(['-i',f'Fall Line - 60s {movie}.mp4'],n)
 rates(raw,actual,0,tag+"Cinema")
if __name__=='__main__':main(sys.argv[1])