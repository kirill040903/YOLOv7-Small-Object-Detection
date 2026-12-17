#!/usr/bin/env python3
"""Apply compatibility patches to a trusted checkout of upstream WongKinYiu/yolov7.

Usage from repository root: python scripts/patch_yolov7_compat.py /content/yolov7
Note: weights_only=False should only be used with trusted model checkpoints/caches.
"""
from pathlib import Path
import sys
root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path('/content/yolov7')
patches=[
 ('utils/datasets.py','torch.load(cache_path)','torch.load(cache_path, weights_only=False)'),
 ('utils/metrics.py','np.trapz(','np.trapezoid('),
 ('utils/general.py',"torch.load(f, map_location=torch.device('cpu'))",
  "torch.load(f, map_location=torch.device('cpu'), weights_only=False)"),
 ('models/experimental.py','torch.load(w, map_location=map_location)',
  'torch.load(w, map_location=map_location, weights_only=False)'),
 ('train.py','torch.load(weights, map_location=device)',
  'torch.load(weights, map_location=device, weights_only=False)'),
]
for rel,old,new in patches:
    path=root/rel
    if not path.is_file():
        print(f'MISSING {rel}'); continue
    text=path.read_text(encoding='utf-8')
    if new in text:
        print('ALREADY PATCHED:', rel)
    elif old in text:
        changed=text.replace(old,new)
        compile(changed,str(path),'exec')
        path.write_text(changed,encoding='utf-8')
        print('PATCHED:',rel)
    else:
        print('MANUAL REVIEW:',rel)
