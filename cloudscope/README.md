# CloudScope · Point-cloud perception lab

An original CPU-based 3D clustering pipeline built with NumPy, scikit-learn and FastAPI. Generates reproducible synthetic scenes; removes a ground plane through RANSAC; applies optional voxel sampling, DBSCAN clustering and axis-aligned bounding boxes. The UI renders top and isometric projections and exports box data as JSON.

```sh
pip install -r requirements.txt
python -m uvicorn app:app --host 127.0.0.1 --port 8000
python -m unittest -v
```

## Evaluation
Compare voxel sizes across 12 seeded frames. Intersection-over-union matching is one-to-one at a 0.35 threshold; precision and recall are object-proposal metrics, not semantic classification metrics.
```sh
python -c 'from engine import benchmark; print(benchmark())'
```
The included KITTI binary loader is available as a utility, but no real KITTI/nuScenes dataset was tested. The next extension is dataset integration, oriented boxes, real-world validation and export to an annotation platform. No trained detector or GPU is required.

## Pipeline walkthrough

1. Generate a seeded scene with labeled reference boxes.
2. Reduce point density with voxel sampling; remove the estimated ground plane.
3. Group remaining points with DBSCAN and fit axis-aligned boxes to clusters.
4. Match predicted and reference boxes once each using IoU.

Try changing `voxel` and `eps` in `/api/detect?seed=17&voxel=0.25&eps=0.55`. Compare missed objects, false proposals and runtime. Large voxels may remove useful detail; large epsilon values may merge adjacent objects. Record results across several seeds, not just one.
