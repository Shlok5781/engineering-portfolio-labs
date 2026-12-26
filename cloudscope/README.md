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
