from sonic import *
def voice(name,a,b,target,kind='plain',rate=1):
 x=pcm(name+'.wav').mean(axis=0)[n(a):n(b)]
 if rate!=1:x=resample_poly(x,1000,int(round(rate*1000)))
 x=fade(fx.high(x,84,2),.015,.046)
 y=matched(x,-21.5)
 # Fast peak restraint, slower release. A boom mic only a few centimetres from the face.
 v=uniform_filter1d(maximum_filter1d(abs(y),n(.028)),n(.026))
 y=y*np.minimum(1.,(.171/(v+1e-7))**.60)
 y=fx.high(y,93,2)
 if kind=='radio':
  low=fx.band(y,219,4160,2)
  mid=fx.band(y,735,3080,2)
  tin=fx.band(y,1250,2810,2)
  w=.49*y+.86*low+.25*mid+.162*tin
  y=.36*y+.73*np.tanh(4.3*w)/4.0
  y=fx.low(y,6550,2)
 elif kind=='local':
  y=.69*y+.37*fx.band(y,184,6540,2)+.25*fx.band(y,770,3420,1)
 return matched(fade(y,.009,.025),target)
def exchange(guy='Taro',staged=False):
 y=np.zeros((2,n(15)))
 strength=0
 c='CelesteLine'
 tp=voice(guy,.103,.691,-36 if not staged else -33,'local' if staged else 'plain')
 ta=voice(guy,1.198,2.83,-20.6+strength,'radio' if staged else 'plain',.96)
 ca=voice(c,1.358,3.47,-21.55+strength,'local'if staged else 'plain',.995)
 cp=voice(c,.646,1.25,-35.2 if not staged else -32.2,'local'if staged else 'plain')
 relief=voice(guy,3.269,4.625,-31.5 if not staged else -28.9,'radio' if staged else 'plain',.94)
 place(y,2.938,tp,-.06);place(y,3.855,ta,-.055)
 place(y,6.485,cp,.038);place(y,7.047,ca,.022);place(y,10.30,relief,-.055)
 return y
if __name__=='__main__' and 'dry' in sys.argv:
 for t in ['Taro','TaroAlt']:save(t+'Pair.wav',cap(exchange(t)[:,n(2.65):n(12.01)]))

