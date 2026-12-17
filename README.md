# 입력 해상도와 학습 레이어 범위에 따른 YOLOv7 작은 객체 검출 성능 분석

중앙대학교 소프트웨어학부 컴퓨터비전 프로젝트 · 20230859 데니소브 키릴

이 프로젝트는 사전 학습된 **YOLOv7**의 입력 해상도(320 / 640 / 960), 추가 학습하는 레이어 범위, 학습률을 변경하고, 작은 객체 검출 성능이 어떻게 달라지는지 평가한 실험이다. 새 객체 검출 모델을 제안하거나 YOLOv7의 전체 구조를 처음부터 구현·학습한 연구는 아니다.

## 1. 핵심 연구 질문

1. 입력 해상도가 커질 때 COCO 작은 객체 AP_S와 추론 시간은 어떻게 달라지는가?
2. Detection Head만 추가 학습할 때와, 검출 직전 RepConv 레이어까지 학습할 때의 차이는 무엇인가?
3. 기본 학습률에서 성능이 급격히 감소한 현상은 저학습률 재실험에서 완화되는가?

## 2. 데이터와 평가 조건

| 항목 | 내용 |
|---|---|
| 기반 모델 | WongKinYiu의 공식 YOLOv7 (`yolov7.pt`, 사전 학습 모델) |
| 실행 환경 | Google Colab, NVIDIA T4 |
| 추가 학습 데이터 | COCO128, 128장 |
| 최종 검증 데이터 | COCO val2017의 **고정된 무작위 표본 500장**, seed `20261212` |
| 학습 설정 | 입력 640×640, batch size 4, 5 Epoch |
| 평가 입력 해상도 | 320×320 / 640×640 / 960×960 |
| 비교 지표 | Precision, Recall (conf=0.25, IoU=0.50), AP50, AP50:95, AP_S, AP_M, AP_L, 추론 시간 |
| 작은 객체의 정의 | **COCO 원본 주석 면적 1,024 px² 미만 (32²)** |

초기 예비 평가에는 작은 객체가 많은 **60장**을 선별한 별도 표본을 사용했다. 이 값은 최종 무작위 **500장** 결과와 **직접 비교하지 않는다**. 500장 값은 COCO val2017 전체 5,000장의 공식 검증 수치가 아니다.

## 3. 학습 모델 구성

| 모델 | 추가 학습 레이어 | 초기 가중치 | 학습률 조건 |
|---|---|---|---|
| A | 추가 학습 없음 | `yolov7.pt` | 해당 없음 |
| B5 | 105번 Detect만 학습 (0~104 동결) | `yolov7.pt` | `lr0=0.01`, `warmup_bias_lr=0.1` |
| C5 | 102~104번 RepConv + 105번 Detect (0~101 동결) | `yolov7.pt` | B5와 동일 |
| B5-LR | 105번 Detect만 학습 (0~104 동결) | `yolov7.pt` | `lr0=0.0001`, `warmup_bias_lr=0.0001` |
| C5-LR | 102~105번 학습 (0~101 동결) | `yolov7.pt` | B5-LR와 동일 |

**중요:** 모든 미세 조정 모델은 원본 사전 학습 가중치에서 각각 새로 시작한다. 1 Epoch 실험에서 이어받아 5 Epoch 학습한 것이 아니다. 짧은 COCO128 학습을 위해 워밍업 최소 반복 횟수도 조정했으며, 동결한 레이어의 BatchNorm 통계 갱신을 방지했다. 따라서 학습률 차이만으로 모든 현상을 설명할 수 없다.

## 4. 최종 실험 결과: 작은 객체 AP_S

동일한 COCO val2017 표본 500장 기준 (단위: %). 숫자는 본 프로젝트에서 실제 생성한 `results/metrics/500_image_A_B5_C5_lowLR_all_metrics.csv`를 사용했다.

| 모델 | 320 | 640 | 960 |
|---|---:|---:|---:|
| A · 원본 | 23.43% | 38.84% | 41.45% |
| B5 · Detect (기본 LR) | 0.004% | 0.25% | 0.58% |
| C5 · RepConv+Detect (기본 LR) | 0.14% | 2.91% | 4.12% |
| B5-LR · Detect (저 LR) | 22.69% | 38.39% | 41.07% |
| C5-LR · RepConv+Detect (저 LR) | 22.68% | 37.83% | 41.20% |

![5개 모델의 AP_S 해상도별 비교](results/figures/AP_S_comparison_all_5_models.png)

**해석:** 원본 YOLOv7의 AP_S는 해상도 증가와 함께 높아졌으며, 640 입력에서 원본 A는 **38.84%**였다. 기본 학습률 모델 B5·C5는 5 Epoch 뒤 성능이 크게 하락했다. 저학습률 B5-LR·C5-LR은 각각 **38.39%**, **37.83%**로 회복했지만 원본 A보다 높지는 않았다. 이 과정에서는 `lr0`와 `warmup_bias_lr`를 동시에 조정했으므로 **어느 항목이 주원인인지는 확정할 수 없다.**

## 5. 특징 맵(P3/P4/P5) 분석

640×640 입력 기준 P3는 80×80, P4는 40×40, P5는 20×20이다. B5-LR은 Detect만 학습하므로 Detect 바로 앞에 들어가는 특징 맵이 원본과 동일하지만, C5-LR은 RepConv까지 업데이트해 특징 맵 값이 변경되었다.

| 특징 맵 | B5-LR과 A의 MAD | C5-LR과 A의 MAD |
|---|---:|---:|
| P3 | 0 | 0.04147 |
| P4 | 0 | 0.04094 |
| P5 | 0 | 0.05705 |

![P3 P4 P5 비교](results/figures/feature_maps_lowLR.png)

MAD는 **특징 값의 평균 절대 차이**이며, 수치가 커졌다는 사실만으로 검출 성능 향상 또는 작은 객체에 대한 인과 효과가 입증되는 것은 아니다.

## 6. 저장소 구성

```text
notebooks/     최종 통합 Colab 노트북 (실험 전체 소스)
scripts/       YOLOv7 호환성 패치 / 결과 검증용 소스
configs/       COCO128 설정, 학습 파라미터 및 실제 opt YAML
results/
  metrics/     60장 예비 평가 및 500장 최종 평가 CSV
  figures/     실제 검출·특징 맵·성능 그래프 PNG
  metadata/    고정 평가 ID 500개, 실험 조건과 체크섬
logs/          5 Epoch 저학습률 학습 로그
report/        최종보고서 초안 PDF (GitHub URL 최종 반영 필요)
presentation/  최종발표 PDF
archive/       이전 단계 노트북 (참고용)
```

## 7. Google Colab에서 실행하기

**권장 파일:** [`notebooks/YOLOv7_Final_Experiment_20230859.ipynb`](notebooks/YOLOv7_Final_Experiment_20230859.ipynb)

1. Google Colab에서 새 노트북을 업로드하고 **GPU 런타임(T4 등)**을 선택한다.
2. 첫 번째 코드 셀부터 순서대로 실행하면, 노트북이 공식 YOLOv7 저장소와 가중치를 다운로드한다. COCO 이미지도 **Colab 런타임에 `val2017.zip`을 직접 다운로드하여 필요한 이미지만 추출**한다.
3. `FINAL-1`~`FINAL-8`은 500장 비교와 기본 학습률 5 Epoch 실험이다. `RECOVERY-1`~`RECOVERY-5`는 저학습률 재실험이다.
4. 기존 결과를 **다시 학습하지 않고 수치만 확인**하려면 GitHub 저장소를 내려받아 다음을 실행한다.

```bash
python scripts/verify_results.py
```

Colab의 PyTorch·NumPy 버전에 따라 구형 YOLOv7 코드의 로딩/평가 오류가 발생할 수 있다. 이를 해결하기 위해 수정한 코드는 노트북 앞부분과 [`scripts/patch_yolov7_compat.py`](scripts/patch_yolov7_compat.py)에 남겼다. `weights_only=False`는 **신뢰할 수 있는 원본 가중치 및 직접 생성한 캐시**에만 적용한다.

**재현성 주의:** 제출 패키지에는 실행 코드와 출력 결과가 들어 있으나, 전체 5 Epoch GPU 학습을 이 패키지 생성 시점에 재실행한 것은 아니다. Colab의 런타임/의존성 버전이나 원본 YOLOv7 저장소 업데이트에 따라 추가 조정이 필요할 수 있다. 고정 표본 500장 목록은 `results/metadata/coco_val_random_500_seed_20261212.json`에 저장되어 있다.

## 8. 학습 가중치 및 데이터셋 안내

`last.pt`, COCO 원본 이미지, `val2017.zip`, `coco128.zip`은 용량 때문에 이 저장소에 포함하지 않았다. 사전 학습 가중치는 공식 YOLOv7에서 다운로드하며, **프로젝트에서 직접 학습한 B5-LR/C5-LR 체크포인트는 Google Colab 또는 Google Drive에서 별도로 백업해야 한다**. 체크포인트를 공개하려면 GitHub Release 또는 Git LFS를 고려한다. 따라서 이 ZIP만으로 완성된 학습 모델 파일까지 제공되는 것은 아니다.

## 9. 한계

- COCO val2017 전체 5,000장이 아닌 무작위 표본 500장 평가.
- COCO128에 대한 짧은 5 Epoch 추가 학습만 수행.
- 단일 GPU 환경과 고정 평가 표본, 제한된 실험 설정.
- 기본 학습률과 저학습률 실험은 여러 최적화 설정이 함께 변경되어 원인별 기여도를 분리할 수 없음.
- 내부 특징 맵 변화(MAD)가 작은 객체 AP_S 변화의 원인임을 직접 증명하지는 못함.

## 10. 참고문헌 / 원본 출처

1. Wang, C.-Y., Bochkovskiy, A., & Liao, H.-Y. M. (2023). *YOLOv7: Trainable Bag-of-Freebies Sets New State-of-the-Art for Real-Time Object Detectors*. CVPR 2023. https://openaccess.thecvf.com/content/CVPR2023/html/Wang_YOLOv7_Trainable_Bag-of-Freebies_Sets_New_State-of-the-Art_for_Real-Time_Object_Detectors_CVPR_2023_paper.html
2. WongKinYiu. *YOLOv7 Official Repository*. https://github.com/WongKinYiu/yolov7
3. Lin, T.-Y. et al. (2014). *Microsoft COCO: Common Objects in Context*. ECCV 2014. https://cocodataset.org/
4. *COCO Detection Evaluation*. https://cocodataset.org/dataset/detection-eval.htm
5. 프로젝트 내 생성 결과: `results/metrics/`, `results/figures/`, `logs/`.

## 11. 보고서 제출 전 확인

교수님 공지에 따라 **이 GitHub 저장소의 공개 URL을 최종보고서 본문에 반드시 기재**해야 한다. `report/` 폴더의 PDF는 **GitHub 링크 입력 전 초안**이므로, 저장소 생성 뒤 보고서의 URL을 실제 주소로 바꾸고 PDF를 다시 생성한 후 제출한다.

연구 및 원본 소스 출처를 표시한 추가 내용은 [`CREDITS.md`](CREDITS.md)에 정리되어 있다.
