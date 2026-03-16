## 금 시세(탭레이터 표) → 엑셀 저장

주어진 Tabulator 표(`#example-table`)에서 **최대 100개 행**을 수집해 엑셀로 저장합니다.

### 설치

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m playwright install
```

### 실행 (URL에서 직접 크롤링)

```bash
python gold_price_to_excel.py --url "여기에_표가_있는_페이지_URL" --limit 100 --out gold_prices.xlsx
```

### 실행 (저장한 HTML 파일 파싱)

```bash
python gold_price_to_excel.py --html saved.html --limit 100 --out gold_prices.xlsx
```

