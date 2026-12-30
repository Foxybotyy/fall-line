"""Fall Line HDR10 finish from scene-linear Blender half-float camera originals.

The plate file node precedes the SDR transform. Re-map bright spectral colours
before the linear Rec.709 to Rec.2020 conversion. Keep the transfer at float
precision through the 16-bit PQ lookup. Dither only when packing YUV420P10.
"""
from pathlib import Path
import json,sys,subprocess as sp,os,math,time,hashlib
import numpy as np
base=Path(__file__).resolve().parent
os.chdir(base)
from storyTwo import BEATS
def arg(name,d=''):
 return next((v.split('=',1)[1] for v in sys.argv if v.startswith(name+'=')),d)
def pq(x):
 y=(x/10000)**(2610/16384)
 return ((3424/4096+2413/128*y)/(1+2392/128*y))**(2523/32)
def invpq(x):
 y=x**(32/2523)
 return 10000*(np.maximum(0,y-3424/4096)/(2413/128-2392/128*y))**(16384/2610)
# The scene uses linear Rec.709 primaries and D65. Store peak ratios on
# the original half-float domain for a smooth shoulder to 975 cd/m2.
u=np.arange(65536,dtype='<u2').view('<f2').astype(np.float64)
u=np.where(np.isfinite(u)&(u>0),u,0)
def curve(x):
 return -975.*np.expm1(-np.power(x*(206./975.),1.055))
cs=curve(u)
shoulder=(.032+.25*(cs/975.)**1.8)
gain=(cs/np.maximum(u,1e-12)*(1-shoulder)).astype('f')
white=(cs*shoulder).astype('f')
# Convert RGB after the gentle highlight rolloff while retaining hue.
mat=np.array([[.627404,.329283,.043313],[.069097,.919540,.011362],[.016391,.088013,.895596]],dtype=np.float32)
# Taper the colour of blue-black ambient surfaces without tinting the whites.
cool=np.exp(-u/.153)*.016
tones=[(gain*(1-cool)).astype('f'),gain,(gain*(1+cool)).astype('f')]
pk=lambda n: (np.sqrt(n)*(65535./np.sqrt(1000.))+.5).astype(np.uint16)
lut=np.round(65535*pq(np.square(np.linspace(0,1,65536))*1000.)).astype('<u2')
def shape(p):
 d=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,pix_fmt','-of','json',str(p)]))['streams'][0]
 assert d['pix_fmt']=='gbrpf16le',d
 return d['width'],d['height']
def sources(files,tmp,w,h):
 # An implicit gbrpf32 conversion in swscale clamps the specular headroom.
 # Request the original planar half frames without a format conversion.
 tmp.write_text(''.join("file '"+p.absolute().as_posix()+"'\nduration 0.040000\n" for p in files),encoding='utf8')
 cmd=['ffmpeg','-v','error','-xerror','-nostdin','-threads','3','-f','concat','-safe','0','-i',str(tmp),'-vf','setpts=N/(25*TB)','-pix_fmt','gbrpf16le','-fps_mode','passthrough','-f','rawvideo','-']
 with sp.Popen(cmd,stdout=sp.PIPE) as dec:
  for p in files:
   buf=dec.stdout.read(w*h*6)
   assert len(buf)==w*h*6,(p,len(buf))
   yield np.frombuffer(buf,dtype='<u2').reshape(3,h,w)
  assert not dec.stdout.read(1)
  assert dec.wait()==0
def convert(raw,f,fade=True):
 assert ((raw & 31744) != 31744).all(),('non-finite EXR',f)
 G,B,R=[np.where(m<32768,m,np.uint16(0)) for m in raw]
 M=np.maximum(np.maximum(G,R),B)
 g,b,r=(v.view('<f2').astype('f') for v in (G,B,R))
 lift=white[M]
 # Fade in display light, matching a Rec.709 fade applied to encoded values.
 a=np.float32(np.clip((1440-f)/12,0,1)**2.34 if fade else 1.)
 result=np.empty(raw.shape,'<u2')
 lum=np.zeros_like(g)
 peak=0
 for i,c in enumerate(mat):
  out=((r*c[0]+g*c[1]+b*c[2])*tones[i][M]+lift)*a
  peak=max(peak,float(out.max()))
  lum+=out*np.float32([.2627,.6780,.0593][i])
  result[(2,0,1)[i]]=lut[pk(out)]
 assert peak<=979,(f,peak)
 return result,dict(frame=f,rgb_max=round(peak,5),max_y=round(float(lum.max()),5),mean_y=round(float(lum.mean()),6),source_max=round(float(u[M.max()]),5))
# ffmpeg's RGB input surface is full-range; transfer and primaries are
# already correct. Only the YCbCr matrix and final quantization are applied.
Z='zscale=matrixin=gbr:matrix=bt2020nc:rangein=full:range=limited:dither=error_diffusion,format=yuv420p10le'
def stage(dst,files,first=0,skip=True):
 dest=dst/('%04d.yuv'%first)
 rec=dest.with_suffix('.json')
 w,h=shape(files[0])
 if skip and rec.is_file() and dest.is_file():
  hist=json.loads(rec.read_text())
  if len(hist)==len(files) and dest.stat().st_size==len(hist)*w*h*3 and all(o['version']==str(p.stat().st_mtime_ns) for o,p in zip(hist,files)):return hist
 out=dest.with_suffix('.part')
 cmd=['ffmpeg','-v','error','-y','-nostdin','-filter_threads','3','-f','rawvideo','-pixel_format','gbrp16le','-s',f'{w}x{h}','-r','24','-i','-','-vf',Z,'-c:v','rawvideo','-threads:v','2','-pix_fmt','yuv420p10le','-f','rawvideo',str(out)]
 hist=[];start=time.time()
 with sp.Popen(cmd,stdin=sp.PIPE) as enc:
  for p,z in zip(files,sources(files,dst/'current.txt',w,h),strict=True):
   y,measure=convert(z,int(p.stem),fade=False)
   measure['version']=str(p.stat().st_mtime_ns)
   enc.stdin.write(memoryview(y).cast('B'));hist.append(measure)
   if len(hist) in (1,12,24,36):print('HDR',p,measure['rgb_max'],measure['mean_y'],round(time.time()-start,2),flush=True)
  enc.stdin.close()
  assert enc.wait()==0
 assert out.stat().st_size==len(hist)*w*h*3
 os.replace(out,dest);rec.write_text(json.dumps(hist,indent=1),encoding='ascii')
 return hist
def encode(dst,movie,files,test=False):
 w,h=shape(files[0])
 chunks=sorted(dst.glob('*.yuv'))
 data=sum([json.loads(ch.with_suffix('.json').read_text()) for ch in chunks],[])
 assert [d['frame'] for d in data]==[int(p.stem) for p in files]
 assert all(d['version']==str(p.stat().st_mtime_ns) for d,p in zip(data,files))
 cll=math.ceil(max(d['rgb_max'] for d in data));fall=math.ceil(max(d['mean_y'] for d in data))
 assert 0<fall<cll<=1000
 print('HDR content peak / average',cll,fall,'cd/m2',flush=True)
 flags=f'hdr10=1:hdr10-opt=1:repeat-headers=1:colorprim=bt2020:transfer=smpte2084:colormatrix=bt2020nc:range=limited:max-cll={cll},{fall}:pools=8:frame-threads=3:log-level=error'
 timeline=json.loads((base/'story60.json').read_text(encoding='utf8'))
 seek=','.join(f'{(c["start"]-1)/24:.8f}' for c in timeline['shots'])
 stagefile=movie.with_suffix('.encoding.mp4')
 cmd=['ffmpeg','-v','warning','-y','-stats','-stats_period','20','-f','rawvideo','-pixel_format','yuv420p10le','-s',f'{w}x{h}','-framerate','24','-i','-','-i','cloudRadio/ReceiverE.wav','-i','chapters60.ffmeta','-map','0:v','-map','1:a','-map_metadata','2','-map_chapters','-1' if test else '2','-c:v','libx265','-profile:v','main10','-pix_fmt','yuv420p10le','-preset','fast' if test else 'medium','-crf','13','-tag:v','hvc1','-colorspace','bt2020nc','-color_primaries','bt2020','-color_trc','smpte2084','-color_range','tv','-x265-params',flags,'-g','48','-keyint_min','1','-force_key_frames',seek,'-fps_mode:v','cfr','-video_track_timescale','24000','-c:a','aac','-b:a','320k','-ar','48000','-ac','2','-metadata','title=Fall Line  /  HDR','-movflags','+faststart','-t',f'{len(files)/24:.9f}',str(stagefile)]
 with sp.Popen(cmd,stdin=sp.PIPE) as proc:
  for cl in chunks:
   with cl.open('rb') as src:
    while s:=src.read(4*2**20):proc.stdin.write(s)
  proc.stdin.close();assert proc.wait()==0
 verify(stagefile,len(files),w,h,cll,fall,test)
 os.replace(stagefile,movie)
 print('HDR SEALED',movie, movie.stat().st_size,flush=True)
def verify(movie,n=1440,w=2048,h=858,cll=None,fall=None,test=False):
 j=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-show_chapters','-of','json',str(movie)]))
 v,a=j['streams'][:2]
 assert v['pix_fmt']=='yuv420p10le' and v['codec_name']=='hevc' and v['codec_tag_string']=='hvc1'
 assert [v[q]for q in ('color_space','color_transfer','color_primaries','color_range')]==['bt2020nc','smpte2084','bt2020','tv']
 assert v['width']==w and v['height']==h and int(v['nb_frames'])==n
 assert v['avg_frame_rate']=='24/1' and abs(float(v['duration'])-n/24)<.0001
 assert a['sample_rate']=='48000' and a['channels']==2 and abs(float(a['duration'])-n/24)<.002
 if not test:
  assert len(j['chapters'])==len(BEATS)
  for ch,(f,t) in zip(j['chapters'],BEATS):assert abs(float(ch['start_time'])-(f-1)/24)<.0011 and ch['tags']['title']==t
 side=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-read_intervals','%+#1','-show_frames','-of','json',str(movie)]))['frames'][0]['side_data_list']
 peak=next(o for o in side if 'max_content' in o)
 if cll: assert peak['max_content']==cll and peak['max_average']==fall
 sp.run(['ffmpeg','-v','error','-xerror','-threads','7','-i',str(movie),'-map','0:v','-map','0:a','-f','null','-'],check=True)
 print('Verified 10-bit PQ',n,w,h,peak,flush=True)
if __name__=='__main__':
 test='test' in sys.argv
 src=Path(arg('source','benchEXR' if test else 'twoLinear'))
 dst=Path(arg('dir','pqtest' if test else 'twoPQ'));dst.mkdir(exist_ok=True)
 movie=Path(arg('movie','pqtest.mp4' if test else 'Fall Line - 60s 2K HDR.mp4'))
 if 'verify' in sys.argv:verify(movie);sys.exit()
 files=sorted(src.glob('????.exr')) if test else [src/('%04d.exr'%f) for f in range(1,1441)]
 if 'stage' in sys.argv:
  for start in range(0,len(files),36):
   if start>=int(arg('limit','1440')):break
   part=files[start:start+36]
   if not all(p.exists() for p in part) and 'partial' in sys.argv:continue
   stage(dst,part,0 if test else start+1)
 if 'encode' in sys.argv:encode(dst,movie,files,test)