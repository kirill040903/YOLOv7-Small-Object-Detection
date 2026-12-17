#!/usr/bin/env python3
"""Validate saved 500-image COCO evaluation results without requiring a GPU."""
from pathlib import Path
import csv, math

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / 'results/metrics/500_image_A_B5_C5_lowLR_all_metrics.csv'
with CSV_PATH.open(newline='', encoding='utf-8') as f:
    rows=list(csv.DictReader(f))
assert len(rows)==15, f'Expected 15 rows, got {len(rows)}'
expected={'A_original','B5_Detect','C5_RepConv_Detect','B5_lowLR','C5_lowLR'}
assert set(r['experiment'] for r in rows)==expected
for group in expected:
    sub=[r for r in rows if r['experiment']==group]
    assert {int(r['resolution']) for r in sub}=={320,640,960}
    assert all(int(r['n_images'])==500 for r in sub)
    for r in sub:
        for metric in ['AP50','AP50:95','AP_S','AP_M','AP_L']:
            assert math.isfinite(float(r[metric]))
            assert 0 <= float(r[metric]) <= 1
print('15 rows / 5 models / 3 resolutions / 500 images validated.')
print(f'{"MODEL":23} {"320 AP_S":>10} {"640 AP_S":>10} {"960 AP_S":>10}')
for name in ['A_original','B5_Detect','C5_RepConv_Detect','B5_lowLR','C5_lowLR']:
    values={int(r['resolution']):float(r['AP_S'])*100 for r in rows if r['experiment']==name}
    print(f'{name:23} {values[320]:10.4f} {values[640]:10.4f} {values[960]:10.4f}')
