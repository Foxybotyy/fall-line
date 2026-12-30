"""Projection print and edit utilities for Fall Line."""
from pathlib import Path
import json,sys,subprocess,os,hashlib,time,math
import numpy as np
from scipy.interpolate import PchipInterpolator
from storyTwo import *
base=Path(__file__).resolve().parent
os.chdir(base)
timeline=json.loads((base/'story60.json').read_text(encoding='utf8'))
def prep():
 m=[';FFMETADATA1','title=Fall Line','comment=Rescue 07 and 09  /  A 60-second canyon rescue. Cloud climb. Mix B with Celeste on the return channel.','genre=Action']
 for i,(f,title) in enumerate(BEATS):
  end=BEATS[i+1][0]-1 if i+1<len(BEATS) else END
  m+=['[CHAPTER]','TIMEBASE=1/24','START='+str(f-1),'END='+str(end),'title='+title]
 (base/'chapters60.ffmeta').write_text('\n'.join(m)+'\n',encoding='utf8')
 # A restrained display-referred print curve. RGB triples in red-major LUT order.
 n=41
 blue,green,red=np.meshgrid(*([np.linspace(0,1,n)]*3),indexing='ij')
 rgb=np.stack((red,green,blue),axis=-1)
 lum=rgb@np.array([.2126,.7152,.0722])
 def field(x):return x[:,:,:,None]
 a=PchipInterpolator([0,.025,.065,.142,.25,.408,.57,.78,.925,1.],
  [.009,.026,.064,.143,.259,.424,.595,.8,.932,.993])
 # Keep light in shadowed steel. Chroma compresses near paper white and black.
 end=field(a(lum))
 v=np.exp(-np.square((lum-.182)/.249))
 l=np.exp(-np.square((lum-.816)/.271))
 sat=1.-.138*v-.082*l
 y=end+field(sat)*(rgb-field(lum))
 # Cold metal and clear blue sky in shadow, restrained gold in the sunlight.
 sky=v*np.clip(lum/.092,0,1)
 sun=l*np.clip((1.-lum)/.157,0,1)
 y+=field(sky)*np.array([-.009,.0031,.0134])+field(sun)*np.array([.006,.0022,-.0055])
 # A slight lift to the cool edge of the nacelles and signal light.
 cold=np.clip((blue-red+.012)*3,0,1)*np.exp(-((lum-.362)/.36)**2)
 y+=field(cold)*np.array([-.002,.007,.006])
 lut=base/'rescue60.cube'
 with lut.open('w',encoding='ascii') as f:
  f.write('TITLE "Fall Line 09"\nLUT_3D_SIZE '+str(n)+'\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n')
  np.savetxt(f,np.clip(y,0.,1.).reshape(-1,3),fmt='%.7f')
 return lut
def vf(fade=True,grain=True,grade=True):
 parts=['format=gbrp16le']
 if grade:parts+=['lut3d=file=rescue60.cube:interp=tetrahedral']
 # Prevent swscale from picking an SD luma matrix. RGB values are already
 # display referred. Preserve 16-bit precision until final YCbCr dither.
 parts+=['zscale=matrixin=gbr:matrix=bt709:rangein=full:range=limited:dither=error_diffusion','format=yuv420p']
 if grain:parts+=['noise=c0s=2:c0f=t+u:c0_seed=7635']
 if fade:parts+=['fade=t=out:s=1427:n=12:color=black']
 return ','.join(parts+['setsar=1','setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'])
def handle(cmd):
 print('CMD',subprocess.list2cmdline(cmd),flush=True)
 subprocess.run(cmd,check=True)
def enc(inputdir,out,master=False,test=0):
 prep()
 seekpts=','.join(f'{(c["start"]-1)/24:.8f}' for c in timeline['shots'])
 cuts=[(f-1)/24 for f,label in BEATS]
 src=base/inputdir
 n=test or END
 sizes=[(src/('%04d.png'%i)).stat().st_size for i in range(1,n+1)]
 assert min(sizes)>5000
 w=out.stem+'.staging.mp4'
 opts=['ffmpeg','-hide_banner','-nostdin','-loglevel','warning','-stats','-stats_period','15','-y','-filter_threads','4',
  '-framerate','24','-start_number','1','-i',str(src/'%04d.png'),'-i','cloudRadio/ReceiverE.wav']
 opts+=['-i','chapters60.ffmeta','-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2' if not test else '-1']
 opts+=['-vf',vf(False),'-c:v','libx264','-profile:v','high','-pix_fmt','yuv420p',
  '-crf','13' if master else '15','-preset','slow' if master else 'medium','-threads:v','11',
  '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
  '-g','48','-keyint_min','1','-force_key_frames',seekpts,'-fps_mode:v','cfr','-video_track_timescale','24000',
  '-c:a','aac','-b:a','320k','-ar','48000','-ac','2','-movflags','+faststart','-t',f'{n/24:.9f}',w]
 if test:
  manifest=base/(out.stem+'-excerpt.ffconcat')
  manifest.write_text(''.join("file '"+(src/('%04d.png'%i)).resolve().as_posix()+"'\nduration 0.041666667\n" for i in range(1,n+1)),encoding='utf8')
  opts[opts.index('-framerate'):opts.index('cloudRadio/ReceiverE.wav')-1]=['-f','concat','-safe','0','-i',str(manifest)]
  opts[opts.index('-vf')+1]='settb=1/24,setpts=N,'+vf(False)
  opts[opts.index('-fps_mode:v'):opts.index('-fps_mode:v')]=['-r','24']
 handle(opts)
 if not test:probe(w,master,False)
 os.replace(w,out)
 print('DELIVERY',out,out.stat().st_size,flush=True)
def probe(movie,master,deep=True):
 keys=['ffprobe','-v','error','-show_streams','-show_chapters','-show_format','-of','json',str(movie)]
 data=json.loads(subprocess.check_output(keys))
 streams=data['streams'];v=next(x for x in streams if x['codec_type']=='video');a=next(x for x in streams if x['codec_type']=='audio')
 print('VIDEO',v['width'],v['height'],v['nb_frames'],v['r_frame_rate'],v['duration'],v['color_space'],v['pix_fmt'],v.get('bit_rate'))
 print('AUDIO',a['sample_rate'],a['channels'],a['duration'],a.get('bit_rate'))
 print('CHAPTERS',len(data['chapters']),[c['tags']['title']for c in data['chapters']])
 assert v['nb_frames']=='1440' and v['r_frame_rate']=='24/1' and v['avg_frame_rate']=='24/1'
 assert v['width']==(2048 if master else 1280) and v['height']==(858 if master else 536)
 assert v['codec_name']=='h264' and v['color_space']=='bt709' and v['pix_fmt']=='yuv420p'
 assert a['codec_name']=='aac' and a['sample_rate']=='48000' and a['channels']==2
 assert abs(float(v['duration'])-60)<.0001 and abs(float(a['duration'])-60)<.001
 assert len(data['chapters'])==len(BEATS)
 for ch,(f,title) in zip(data['chapters'],BEATS):assert abs(float(ch['start_time'])-(f-1)/24)<.0011 and ch['tags']['title']==title
 if deep:
  handle(['ffmpeg','-v','error','-xerror','-i',str(movie),'-map','0:v','-map','0:a','-f','null','-'])
  print('DECODE PASSED',movie)
 return data
if __name__=='__main__':
 args=sys.argv[1:]
 if 'prepare' in args:prep()
 if 'encode' in args:
  master='master' in args
  enc('twoFinal' if master else 'review60',base/(MOVIE if master else PROXY),master)
 if 'validate' in args:
  master='master' in args;probe(base/(MOVIE if master else PROXY),master)
 if 'test' in args:enc('review60',base/'short_test60.mp4',test=10)