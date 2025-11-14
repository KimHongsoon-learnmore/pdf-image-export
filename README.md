# PDF 이미지 추출기 (PyMuPDF + PyQt5)

간단한 GUI를 통해 PDF 내부 이미지를 모두 추출하여 지정한 폴더에 저장합니다.

## 기능
- PDF 파일 선택
- 출력(다운로드) 폴더 선택
- 진행률 표시 (페이지 단위)
- 추출된 이미지 개수 로그 출력
- PNG 포맷 저장 (CMYK/알파 보정 처리)

## 설치
```bash
pip install -r requirements.txt
```

## 실행
```bash
python test.py
```

## 사용 방법
1. `PDF 선택` 버튼으로 대상 PDF를 고릅니다.
2. `폴더 선택` 버튼으로 이미지를 저장할 출력 폴더를 지정합니다.
3. `이미지 추출 시작` 버튼을 누르면 페이지 진행률과 로그가 표시됩니다.
4. 완료 후 출력 폴더에 `page{n}_img{m}_xref{xref}.png` 형식으로 저장됩니다.

## 구조
- `pdf_image_extractor.py`: 실제 이미지 추출 로직
- `test.py`: PyQt5 GUI 및 스레드 처리

## 패키징 (PyInstaller)
1. 가상환경에서 PyInstaller 설치 (이미 설치했다면 생략):
	```bash
	python -m pip install PyInstaller
	```
2. 스펙 파일(`pdf_image_export.spec`)을 사용해 빌드:
	```bash
	cd PDF_Image_Export
	python -m PyInstaller pdf_image_export.spec
	```
3. 결과 실행 파일 위치:
	- `PDF_Image_Export/dist/PDFImageExtractor/PDFImageExtractor.exe`
4. 콘솔 창 숨김(`console=False`) 설정되어 GUI만 표시됩니다.
5. 아이콘 추가하려면 spec의 `EXE` 생성 부분에 `icon='경로.ico'` 추가.
6. 단일 파일 옵션 필요 시 (압축 후 하나의 exe):
	```bash
	python -m PyInstaller --noconsole --onefile test.py -n PDFImageExtractor
	```
	(단일 파일은 첫 실행 시 로드 시간이 길고 PyMuPDF/Qt 때문에 용량이 커질 수 있음)

## 참고
- 일부 PDF는 동일 이미지를 여러 번 참조할 수 있습니다. (xref 기준 중복 방지 로직이 필요하면 개선 가능)
- 추출 실패한 이미지(xref 생성 불가)는 건너뜁니다.

## 향후 개선 아이디어
- 중복 이미지 스킵 옵션(해시 기반)
- 에러 상세 로그 파일로 저장
- 다국어 지원(i18n)
- 드래그 앤 드롭 지원
