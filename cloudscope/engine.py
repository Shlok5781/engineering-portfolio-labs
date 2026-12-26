"""Original CPU-based point-cloud clustering and benchmark."""
import time
import numpy as np
from sklearn.cluster import DBSCAN

def scene(seed=17, frames=1, points_per_object=360):
    rng=np.random.default_rng(seed)
    centers=np.array([[-5,4,1.1],[2,7,0.9],[6,-3,1.3],[-1,-4,0.8]])
    dims=np.array([[2.2,4.2,1.6],[1.7,3.3,1.4],[2.8,4.0,2.0],[0.8,0.8,1.4]])
    for f in range(frames):
        ground=np.c_[rng.uniform(-12,12,3000),rng.uniform(-12,12,3000),rng.normal(0,.025,3000)]
        boxes=[]; data=[ground]
        for c,d in zip(centers,dims):
            c=c+np.array([.10*f,.04*f,0])
            pts=c+rng.uniform(-.5,.5,(points_per_object,3))*d
            data.append(pts);boxes.append([*(c-d/2),*(c+d/2)])
        clutter=rng.uniform([-12,-12,.2],[12,12,2.8],(40,3))
        yield np.vstack([*data,clutter]),np.array(boxes)

def voxel(points,size):
    if size<=0:return points
    keys=np.floor(points/size).astype(np.int64)
    _,idx=np.unique(keys,axis=0,return_index=True)
    return points[np.sort(idx)]

def ground_remove(points,threshold=.12,iterations=50,seed=9):
    rng=np.random.default_rng(seed); best=np.zeros(len(points),bool)
    if len(points)<3:return points
    for _ in range(iterations):
        a,b,c=points[rng.choice(len(points),3,replace=False)]
        normal=np.cross(b-a,c-a); norm=np.linalg.norm(normal)
        if norm<1e-9:continue
        normal/=norm
        if abs(normal[2])<.9:continue
        mask=np.abs((points-a)@normal)<threshold
        if mask.sum()>best.sum(): best=mask
    return points[~best]

def detect(points,voxel_size=.13,eps=.55,min_samples=7):
    start=time.perf_counter()
    points=np.asarray(points,dtype=float)
    if points.ndim!=2 or points.shape[1]!=3: raise ValueError("Expected Nx3 point cloud")
    points=points[np.isfinite(points).all(axis=1)]
    sampled=voxel(points,voxel_size)
    foreground=ground_remove(sampled)
    if not len(foreground):return {'boxes':[],'points':[],'labels':[],'input':len(points),'sampled':len(sampled),'ms':(time.perf_counter()-start)*1000}
    labels=DBSCAN(eps=eps,min_samples=min_samples).fit_predict(foreground)
    boxes=[]
    for label in sorted(set(labels)-{-1}):
        cluster=foreground[labels==label]
        boxes.append({'id':int(label),'bounds':[*cluster.min(axis=0),*cluster.max(axis=0)],'count':len(cluster)})
    return {'boxes':boxes,'points':foreground.tolist(),'labels':labels.tolist(),'input':len(points),'sampled':len(sampled),'ms':(time.perf_counter()-start)*1000}

def iou(a,b):
    a=np.array(a);b=np.array(b)
    inter=np.prod(np.maximum(np.minimum(a[3:],b[3:])-np.maximum(a[:3],b[:3]),0))
    union=np.prod(np.maximum(a[3:]-a[:3],0))+np.prod(np.maximum(b[3:]-b[:3],0))-inter
    return float(inter/union) if union else 0.

def score(pred,truth,threshold=.35):
    candidates=sorted(((iou(p,t),i,j) for i,p in enumerate(pred) for j,t in enumerate(truth)),reverse=True)
    used_p=set();used_t=set();matches=[]
    for val,i,j in candidates:
        if val>=threshold and i not in used_p and j not in used_t:
            used_p.add(i);used_t.add(j);matches.append(val)
    n=len(matches)
    return {'precision':n/max(len(pred),1),'recall':n/max(len(truth),1),'mean_iou':float(np.mean(matches)) if matches else 0.}

def load_kitti(path):
    arr=np.fromfile(path,dtype=np.float32)
    if len(arr)%4:raise ValueError("KITTI binary must have four float32 values per point")
    return arr.reshape(-1,4)[:,:3]

def benchmark(frames=12):
    rows=[]
    for size in [0,.13,.25]:
        stats=[];times=[];sizes=[]
        for pts,truth in scene(frames=frames):
            r=detect(pts,size);times.append(r['ms']);sizes.append(r['sampled'])
            stats.append(score([b['bounds'] for b in r['boxes']],truth))
        rows.append({'voxel':size,'frames':frames,'median_ms':round(float(np.median(times)),2),'mean_sampled':round(float(np.mean(sizes)),1),**{k:round(float(np.mean([x[k] for x in stats])),4) for k in stats[0]}})
    return rows
