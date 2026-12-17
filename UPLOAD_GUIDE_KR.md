# GitHub 업로드 안내

1. [GitHub](https://github.com/)에서 새 저장소 생성 → 이름 `YOLOv7-Small-Object-Detection` (기존 프로젝트가 없다면 public 권장).
2. `YOLOv7_GitHub_Submission_20230859.zip`을 컴퓨터에 압축 해제한다.
3. 압축 해제한 **폴더 안의 파일과 하위 폴더들**(`README.md`, `notebooks/`, `scripts/`, `results/` 등)을 저장소 루트에 업로드한다. ZIP 하나만 올리는 방식은 권장하지 않는다.
4. GitHub의 **Add file → Upload files**를 사용하거나 아래 명령어를 프로젝트 루트에서 실행한다. (git 설치 필요)

```bash
git init
git add .
git commit -m "Add YOLOv7 experiments, results, and report"
git branch -M main
git remote add origin https://github.com/<YOUR_USERNAME>/YOLOv7-Small-Object-Detection.git
git push -u origin main
```

5. GitHub에서 README 이미지와 노트북 열림을 확인한다. `scripts/verify_results.py`를 실행해 결과가 15개 행인지 확인한다.
6. 최종보고서에 `https://github.com/<YOUR_USERNAME>/YOLOv7-Small-Object-Detection`의 **실제 주소**를 추가하고 PDF를 다시 내보낸 뒤 제출한다.
7. `last.pt` 가중치와 Google Colab에서 생성한 원본 로그/추가 설정은 별도로 백업한다. .pt는 ZIP에 없다.

참고: 본 패키지의 `report/` PDF에는 GitHub URL이 아직 반영되지 않았다. PDF를 그대로 최종 제출하지 말고 실제 링크를 넣어 수정해야 한다.
