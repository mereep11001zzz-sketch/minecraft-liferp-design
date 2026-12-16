"""J3 controller to physics and back. State curves are evaluated in local joint coordinates."""
from lab import *
import mujoco as mj
from scipy.spatial.transform import Slerp

def starts(k):
    return dict(upper=88 if k=='catch' else 4,lower=4 if k=='catch' else 8,
                palm=-52 if k=='catch' else 0,thigh=18 if k=='kneel' else 0,
                shin=88 if k=='kneel' else 0,foot=24 if k=='kneel' else 0)
def posture(m,k,angles):
    return np.deg2rad([angles.get(n,0)-starts(k).get(n,0) for n in
        (m.joint(i).name.split('_')[-1] for i in range(1,m.njnt))])
def track(m,poses,active):
    # Build the pose-space contact set before integrating the horizontal support anchor.
    data=mj.MjData(m);N=len(poses)
    p=np.empty((N,m.ngeom,3));R=np.empty((N,m.ngeom,3,3))
    for i,x in enumerate(poses):
        data.qpos[:]=x
        mj.mj_fwdPosition(m,data)
        p[i]=data.geom_xpos;R[i]=data.geom_xmat.reshape(-1,3,3)
    return p,R
def lead(m,d,k,axis,rot0,omega,rate):
    n=rate;u=np.arange(n+1)/n
    end=Rotation.from_matrix(rot0).magnitude();speed=np.linalg.norm(omega)
    if speed>end*2:
        theta=end*u**(speed/end)
    else:theta=end*sm(u,0,1)+speed*(u-1)*u**3
    poses=np.zeros((len(u),m.nq))
    poses[:,3:7]=np.roll(Rotation.from_rotvec(theta[:,None]*axis).as_quat(),1,axis=1)
    start=starts(k)
    start.update(upper=84 if k=='catch' else -7,lower=7 if k=='catch' else 24)
    poses[:,7:]=(1-sm(u,.05,.8))[:,None]*posture(m,k,start)
    active=m.geom_bodyid!=0
    p,R=track(m,poses,active)
    verts=((signs*m.geom_size[active,None,:])@R[:,active].swapaxes(-1,-2)+p[:,active,None,:]).reshape(n+1,-1,3)
    # Pin the supporting corner at the tipping edge, not the root.
    foot=verts[-1,:,1].argmin()
    path=d.qpos[:3]+verts[-1,foot]-verts[:,foot]
    path[:,1]=.008-verts[:,:,1].min(1)
    poses[:,:3]=path
    original=d.qvel.copy()
    d.qpos[:]=poses[-1]
    # Backward derivative of the actual incoming poses, including joint velocities.
    va=np.zeros(m.nv);vb=va.copy()
    mj.mj_differentiatePos(m,va,1/rate,poses[-2],poses[-1])
    mj.mj_differentiatePos(m,vb,1/rate,poses[-3],poses[-2])
    d.qvel[:]=1.5*va-.5*vb
    mj.mj_forward(m,d)
    p[:,active]+=path[:,None,:]
    return p[:-1],R[:-1],float(np.max(abs(original-d.qvel))),float(np.linalg.norm(d.qvel))
def stand(m,d,k,rate):
    # Forward, active recovery. New elbow and thigh flexion before extension.
    # The controller provides assistance; this is not a claim of passive balance.
    n=3*rate;u=np.arange(n+1)/n
    poses=np.zeros((len(u),m.nq));active=m.geom_bodyid!=0
    init=Rotation.from_quat(np.roll(d.qpos[3:7],-1))
    forward=init.apply([0,0,-1])
    yaw=0 if k!='side' else np.rad2deg(np.arctan2(-forward[0],-forward[2]))
    kneeling=k in ('kneel','front','catch')
    target=Y(yaw)@X(-25 if kneeling else -12)
    def blend(A,B,t):
        return Slerp([0,1],Rotation.from_matrix([A,B]))(t).as_matrix()
    p1=sm(u,.11,.64);p2=sm(u,.60,.98)
    mats=blend(init.as_matrix(),target,p1)@blend(I,target.T@Y(yaw),p2)
    poses[:,3:7]=np.roll(Rotation.from_matrix(mats).as_quat(),1,axis=1)
    bend=posture(m,k,dict(upper=86 if k=='catch' else 62,lower=8 if k=='catch' else 34,
                         palm=-51 if k=='catch' else -17,thigh=58,shin=96,foot=24,abdomen=-2,head=8))
    rest=posture(m,k,dict(upper=21 if k=='catch' else 4,lower=8,
                         palm=0,thigh=3,shin=6,foot=3))
    for j in range(1,m.njnt):
        part=m.joint(j).name.split('_')[-1]
        t0=.015 if part in ('head','lower','upper','palm') else .085
        poses[:,6+j]=d.qpos[6+j]+(bend[j-1]-d.qpos[6+j])*sm(u,t0,.52)+(rest[j-1]-bend[j-1])*sm(u,.69 if part in ('upper','lower','palm') else .57,1)
    # Release the temporary bracing range after the palms leave the surface.
    tangent=u*3*(1-sm(u,0,.065))
    poses[:,7:]+=tangent[:,None]*d.qvel[6:]
    for j in range(1,m.njnt):
        lo,hi=m.jnt_range[j]
        if k=='catch' and m.joint(j).name.endswith('upper'):lo=np.deg2rad(-28-88)
        if k=='catch' and m.joint(j).name.endswith('palm'):hi=np.deg2rad(4+52)
        poses[:,6+j]=np.clip(poses[:,6+j],lo,hi)
    p,R=track(m,poses,active)
    verts=((signs*m.geom_size[active,None,:])@R[:,active].swapaxes(-1,-2)+p[:,active,None,:]).reshape(n+1,-1,3)
    path=np.zeros((len(u),3));path[0]=d.qpos[:3]
    height=verts[:,:,1].min(1)
    delta=np.diff(verts,axis=0)
    for i in range(1,len(u)):
        # Solve planar translation for the near-ground contact patch.
        weights=np.exp(-(verts[i-1,:,1]-height[i-1])/.08)
        path[i]=path[i-1]-np.average(delta[i-1],weights=weights,axis=0)
    path[:,1]=-height+.008+(path[0,1]+height[0]-.008)*(1-sm(u,0,.1))
    p[:,active]+=path[:,None,:]
    return p[1:],R[1:]
