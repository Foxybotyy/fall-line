"""Check the rendered sequence and the projection copy independently."""
import argparse,csv,hashlib,json,os,re,struct,subprocess,sys,tempfile,time,zlib
from pathlib import Path
import numpy as np
from scipy.signal import correlate,correlation_lags
from storyTwo import *
os.chdir(ROOT)
timeline=json.loads((ROOT/'story60.json').read_text(encoding='utf8'))
shots=timeline['shots']
def verify_png(f,dim):
 # Sanity check the actual bytes before an encoder reads a sequence,
 # including complete IDAT chunks and a valid end marker.
 b=f.read_bytes()
 if b[:8]!=b'\x89PNG\r\n\x1a\n' or b[12:16]!=b'IHDR':raise ValueError('PNG signature')
 p=8; pieces=0; end=False
 while p+12<=len(b):
  length=struct.unpack_from('>I',b,p)[0]
  ln=12+length
  if p+ln>len(b):raise ValueError('truncated chunk near '+str(p))
  what=b[p+4:p+8]
  crc=struct.unpack_from('>I',b,p+8+length)[0]
  if zlib.crc32(memoryview(b)[p+4:p+8+length])!=crc:raise ValueError(str(what)+' CRC')
  if what==b'IHDR':
   w,h,depth,typ=struct.unpack_from('>IIBB',b,p+8)
   if (w,h,depth,typ)!=dim:raise ValueError('unexpected header '+str((w,h,depth,typ)))
  if what==b'IDAT':pieces+=1
  if what==b'IEND':end=True
  p+=ln
  if end:break
 if p!=len(b) or pieces==0 or not end:raise ValueError('incomplete structure')
 return hashlib.sha256(b).hexdigest()
def check(src,partial=False):
 dim=(1280,536,8,2) if src.name in ('review60','skyReview','review45R') else (2048,858,16,2)
 existing=[i for i in range(1,END+1) if (src/('%04d.png'%i)).is_file()]
 cache=Path(src.name+'_hashes.json')
 known={}
 if cache.is_file():known=json.loads(cache.read_text())
 seen={};problems=[];size=0;new=0
 for i in existing:
  f=src/('%04d.png'%i);s=f.stat();mark=(s.st_size,s.st_mtime_ns)
  try:
   if f.name not in known or tuple(known[f.name][:2])!=mark:
    known[f.name]=[*mark,verify_png(f,dim)];new+=1
   dig=known[f.name][-1];size+=s.st_size
   if dig in seen:problems.append([i,'same as '+str(seen[dig])])
   seen[dig]=i
  except Exception as ex:problems.append([i,repr(ex)])
 seq=0
 for i in existing:
  if i!=seq+1:break
  seq+=1
 temp=cache.with_suffix('.part');temp.write_text(json.dumps(known,indent=0));os.replace(temp,cache)
 print(src.name,len(existing),'frames',new,'new checksums','contiguous to',seq,'(%.3fs)'%(seq/24),'%.2fGiB'%(size/1024**3),len(problems),'problems',problems[:12])
 if not partial and len(existing)!=END:raise RuntimeError('Missing frames '+str(sorted(set(range(1,END+1))-set(existing))[:40]))
 if problems:raise RuntimeError('Sequence validation failed')
 return existing,seq
def array_in(src,stop):
 scale='scale=192:80:flags=area,format=rgb24'
 seq=src.is_dir()
 inp=['-framerate','24','-start_number','1','-i',str(src/'%04d.png')] if seq else ['-i',str(src)]
 cmd=['ffmpeg','-nostdin','-xerror','-hide_banner','-loglevel','error','-threads','5','-filter_threads','3']+inp+['-an','-vf',scale,'-frames:v',str(stop),'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-']
 if seq and stop<END:
  # Bound image2's look-ahead to the complete prefix. Other shots may have
  # isolated proof frames past the current end of a live render.
  manifest=ROOT/(src.name+'-prefix.ffconcat')
  manifest.write_text(''.join("file '"+(src/('%04d.png'%i)).resolve().as_posix()+"'\n"for i in range(1,stop+1)),encoding='utf8')
  cmd[cmd.index('-framerate'):cmd.index('-an')]=['-f','concat','-safe','0','-i',str(manifest)]
  cmd[cmd.index('-vf')+1]='settb=1/24,setpts=N,'+scale
 b=subprocess.check_output(cmd)
 return np.frombuffer(b,dtype=np.uint8).reshape(stop,80,192,3)
def frames(src,stop):
 # Small linear areas of camera motion survive this reduction. Metrics are
 # for manual inspection only. Exclude actual editorial cuts and end fade.
 arr=array_in(src,stop)
 pixels=arr.astype(np.float32)
 luma=pixels[:,:,:,0]*.2126+pixels[:,:,:,1]*.7152+pixels[:,:,:,2]*.0722
 avg=luma.mean(axis=(1,2));sigma=luma.std(axis=(1,2))
 delta=np.r_[0.,np.abs(np.diff(luma,axis=0)).mean(axis=(1,2))]
 drift=np.r_[0.,np.diff(avg)]
 jump=np.r_[0.,np.abs(luma[1:-1]*2-luma[:-2]-luma[2:]).mean(axis=(1,2)),0.]
 flicker=np.r_[0.,np.abs(avg[1:-1]*2-avg[:-2]-avg[2:]),0.]
 # A normal camera move should be about as different from its neighbours as
 # the neighbours are from one another. Inspect single-frame reversals.
 gap=np.r_[0.,np.abs(luma[:-2]-luma[2:]).mean(axis=(1,2)),0.]
 impulse=jump/(gap+2)
 forbidden={f for c in shots for f in (c['start'],c['end'])}
 internal=[k for k in range(1,min(stop-1,END-1)) if k+1 not in forbidden]
 flat=[i+1 for i,t in enumerate(sigma) if t<2.5 and i<END]
 repeated=[i+1 for i in range(1,stop) if np.array_equal(arr[i],arr[i-1])]
 print('Decoded',stop,'frames. Flat before end fade',flat,'Repeated',repeated)
 if len(internal)>0:
  print('Luma (0 to 255) min/median/max',np.round(np.percentile(avg[:END],[0,50,100]),1),'final %.1f'%avg[-1])
  for title,metric in [('Brightness spikes',flicker),('Large picture changes',delta),('Possible reversals',impulse),('Lowest motion',-delta)]:
   q=sorted(internal,key=lambda k:float(metric[k]),reverse=True)[:7]
   print(title,' '.join('%d:%.2f'%(k+1,abs(metric[k]))for k in q))
 fmt=src.stem+'_vision.csv'
 with open(fmt,'w',encoding='utf8',newline='')as out:
  w=csv.writer(out);w.writerow(('frame','shot','luma','contrast','mean_change','motion','acceleration','flash','reversal'))
  for k in range(stop):
   sh=next(c['n']for c in shots if c['start']<=k+1<=c['end'])
   w.writerow([k+1,sh]+[round(float(a[k]),4)for a in (avg,sigma,drift,delta,jump,flicker,impulse)])
 assert not flat and not repeated
 if not src.is_dir() and stop==END:
  assert avg[-1]>5 and avg[1079]>5 and sigma[-1]>2.5 and sigma[1079]>2.5
def sound(movie):
 def audio(me):
  data=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-i',str(me),'-map','0:a:0','-vn','-sn','-dn','-f','f32le','-ar','48000','-ac','2','-'])
  return np.frombuffer(data,dtype='<f4').reshape(-1,2)
 ref=audio('cloudRadio/ReceiverE.wav');actual=audio(movie)
 assert ref.shape==(2880000,2) and len(actual)>=len(ref)
 print('Audio decoded samples (incl codec padding)',len(actual))
 actual=actual[:len(ref)]
 assert np.all(np.isfinite(actual))
 print('Stereo correlations',np.round([np.corrcoef(u,v)[0,1]for u,v in zip(actual.T,ref.T)],6),'peak %.2f dBFS'%(20*np.log10(np.max(np.abs(actual)))))
 for t,what in EVENTS:
  i=round(t*48000);h=12000
  a=actual[i-h:i+h].mean(1);b=ref[i-h:i+h].mean(1)
  c=correlate(a,b,mode='full',method='fft')
  lag=correlation_lags(len(a),len(b))[np.argmax(c)]
  rho=float(np.max(c)/(np.linalg.norm(a)*np.linalg.norm(b)))
  print('  %.3f'%t,what,'offset',lag,'correlation %.6f'%rho)
  assert abs(lag)<=1 and rho>.96,(what,rho,lag)
def timestamps(movie):
 p=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time,flags,duration_time','-of','json',str(movie)]))['packets']
 ticks=sorted(p,key=lambda q:float(q['pts_time']))
 assert len(ticks)==1440
 assert all(abs(float(m['pts_time'])-j/24)<1e-5 for j,m in enumerate(ticks))
 assert all(abs(float(m['duration_time'])-1/24)<1e-5 for m in ticks)
 misses=[c['start'] for c in shots if 'K'not in ticks[c['start']-1]['flags']]
 print('Checked 1440 picture timestamps at 24 fps. Missing key frames at cuts',misses)
 assert not misses
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('target',type=Path);p.add_argument('--partial',action='store_true')
 p.add_argument('--vision',action='store_true');p.add_argument('--av',action='store_true');p.add_argument('--only-audio',action='store_true')
 opt=p.parse_args();target=opt.target
 n=END
 if target.is_dir():
  existing,n=check(target,opt.partial)
 if opt.vision and n>=4:frames(target,n)
 if opt.av or opt.only_audio:sound(target)
 if opt.av:timestamps(target)