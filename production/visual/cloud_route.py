"""From the canyon to the cloud deck. Positions in metres and time at 24 frames per second."""
from math import sin,cos,tan,atan,radians as rad,degrees,exp,floor,sqrt,pi
from bisect import bisect_right
from functools import lru_cache
def spl(k,t):
    if t<=k[0][0]:return k[0][1]
    if t>=k[-1][0]:return k[-1][1]
    i=bisect_right(k,(t,1.e9))-1
    a,b,c,d=k[max(i-1,0)],k[i],k[i+1],k[min(i+2,len(k)-1)]
    h=c[0]-b[0]; u=(t-b[0])/h
    l=(c[1]-a[1])*h/(c[0]-a[0]);r=(d[1]-b[1])*h/(d[0]-b[0])
    if (b[1]-a[1])*(c[1]-b[1])<=0:l=0.
    if (d[1]-c[1])*(c[1]-b[1])<=0:r=0.
    return b[1]+(c[1]-b[1])*u*u*(3.-2.*u)+l*u*(1-u)**2+r*u*u*(u-1)
# Speed through the air, elevation of the velocity vector, and bank.
speed=[(-.5,76.15),(0,77.115),(.36,78.9),(1.9,87.9),(3.65,95.4),(4.8,97.5),(6.6,95.6),(8.75,91.2),(10.9,89.5),(12.6,87.6),(15.6,85.7)]
climb=[(-1,6.26),(0,7.226),(.30,8.43),(.9,15.28),(1.58,21.63),(2.55,26.12),(3.62,27.69),(4.88,25.49),(6.28,26.28),(8.31,24.18),(9.98,21.72),(10.9,19.04),(11.73,15.84),(12.87,10.24),(14.31,5.96),(15.64,4.2)]
roll=[(-.3,15.2),(0,19.),(.36,27.2),(1.12,35.7),(1.81,23.65),(2.19,19.1),(2.86,4.7),(3.59,-6.0),(4.28,-10.32),(5.21,-4.88),(6.87,-2.0),(8.55,-16.),(10.84,-23.7),(11.37,-20.3),(12.19,-9.1),(13.56,2.8),(14.88,3.9),(15.64,1.99)]
step=240
def turn(t):
    g=rad(spl(climb,t));dg=rad(spl(climb,t+.012)-spl(climb,t-.012))/.024
    v=spl(speed,t)
    # The vertical component of lift also supplies the pull-up acceleration.
    return -tan(rad(spl(roll,t)))*(9.81*cos(g)+v*dg)/(v*cos(g))
def v3(t,hdg):
    v=spl(speed,t);a=rad(spl(climb,t))
    return (v*cos(a)*cos(hdg),v*cos(a)*sin(hdg),v*sin(a))
start=(2504.,12.,173.,rad(9.454))
def advance(prev,t,dt):
    if dt==0:return prev
    course=prev[-1]+dt*turn(t+.5*dt)
    delta=v3(t+.5*dt,(prev[-1]+course)*.5)
    return tuple(q+dt*v for q,v in zip(prev,delta))+(course,)
T=[start]
for i in range(step*16):
    T.append(advance(T[-1],i/step,1./step))
def state(frame):
    t=(frame-1081)/24.
    j=min(max(0,floor(t*step)),len(T)-1)
    x,y,z,heading=advance(T[j],j/step,t-j/step)
    # A brief shiver at the interface, then the air smooths out.
    rough=.032+.193*exp(-((t-2.36)/.51)**2)+.107*exp(-((t-10.99)/.7)**2)
    pitch=spl(climb,t)+1.774+.39*sin(t*1.3)+rough*sin(t*16.4)
    yaw=degrees(heading)+1.546*exp(-max(t,0)*1.62)+.23*sin(t*1.83)+rough*.48*cos(t*23.31)
    bank=spl(roll,t)+.08*sin(t*6.4)+rough*(sin(t*27.9)+.3*sin(t*43.0))
    return (x,y,z),(bank,-pitch,yaw)
def pose(frame):
    from mathutils import Euler,Vector
    p,r=state(frame)
    return Vector(p),Euler(tuple(map(rad,r)),'XYZ').to_quaternion()
def body(frame,p):
    from mathutils import Vector
    v,q=pose(frame);return v+q@Vector(p)
if __name__=='__main__':
    for fr in [1081,1090,1100,1114,1128,1135,1141,1164,1184,1206,1224,1345,1368,1400,1440]:
        p,r=state(fr)
        print(fr,*[round(q,2)for q in p+r])

