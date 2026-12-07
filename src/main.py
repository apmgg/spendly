import csv
import json
import os
import re
from pathlib import Path
from threading import Lock

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from calculator import total
from llm import LLMClient
from parser import parse_llm_response
from storage import save_expenses
from validator import validate_record

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / 'data' / 'expenses.csv'
lock = Lock()
app = FastAPI(title='Spendly')
app.mount('/static', StaticFiles(directory=ROOT / 'static'), name='static')


class ExpenseInput(BaseModel):
    text: str = Field(min_length=1, max_length=3000)


def demo_extract(text):
    records = []
    for line in text.splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(
            r'(.+?)\s+([0-9][0-9,]*(?:만\s*[0-9,]*)?(?:천\s*[0-9,]*)?원?)',
            line.strip(),
        )
        if not match:
            raise ValueError('데모에서는 한 줄에 항목과 금액을 입력해 주세요. 예: 버거킹 6800원')
        item, amount = match.groups()
        amount = re.sub(r'\s+', '', amount)
        item = item.removesuffix(' 결제').strip()
        category = next((value for keyword, value in [('버거킹', '식비'), ('이마트', '생활비'), ('병원', '의료'), ('스카', '교육')] if keyword in item), '생활비')
        records.append({'item': item, 'amount': amount, 'category': category})
    return json.dumps(records, ensure_ascii=False)


def read_expenses(path):
    path = Path(path)
    if not path.exists():
        return []
    with path.open(encoding='utf-8', newline='') as stream:
        return [{**row, 'amount': int(row['amount'])} for row in csv.DictReader(stream)]


def snapshot():
    rows = read_expenses(CSV_PATH)
    return {'expenses': rows, 'total': total(rows), 'mode': os.getenv('SPENDLY_MODE', 'demo')}

@app.get("/health")
def health():
    if os.getenv("SPENDLY_HEALTH_FAIL") == "true":
        raise HTTPException(
            status_code=503,
            detail="Health check failed"
        )

    return {"status": "ok"}

@app.get('/')
def index():
    return FileResponse(ROOT / 'static' / 'index.html')


@app.get('/api/expenses')
def list_expenses():
    with lock:
        return snapshot()


@app.post('/api/expenses', status_code=201)
def create_expenses(payload: ExpenseInput):
    if not payload.text.strip():
        raise HTTPException(422, '지출 내역을 입력해 주세요.')

    if os.getenv('SPENDLY_MODE', 'demo') == 'chatkhu':
        endpoint = os.getenv('CHATKHU_ENDPOINT')
        model = os.getenv('CHATKHU_MODEL')

        try:
            if not all((endpoint, model, os.getenv('FACTCHAT_API_KEY'))):
                raise RuntimeError('ChatKHU configuration missing')

            import httpx

            raw = LLMClient(
                post=httpx.post,
                endpoint=endpoint,
                model=model
            ).extract(payload.text)

            records = parse_llm_response(raw)

        except (httpx.HTTPError, RuntimeError, ValueError,
                TypeError, KeyError, IndexError):

            # LLM 실패 시 Demo Fallback
            try:
                records = parse_llm_response(
                    demo_extract(payload.text)
                )
            except (ValueError, TypeError, KeyError, IndexError):
                raise HTTPException(
                    422,
                    'LLM 처리 실패 및 Demo Fallback 실패'
                ) from None

    else:
        try:
            records = parse_llm_response(
                demo_extract(payload.text)
            )
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from None
        

    if not records or any(validate_record(row) is not None for row in records):
        raise HTTPException(422, '검증에 실패했습니다. 이번 입력은 저장되지 않았습니다.')
    with lock:
        save_expenses(CSV_PATH, records)
        return snapshot()
