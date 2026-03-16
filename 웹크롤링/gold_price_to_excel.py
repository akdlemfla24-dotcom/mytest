from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import pandas as pd
from bs4 import BeautifulSoup


@dataclass(frozen=True)
class GoldRow:
    date: str
    s_pure: int | None
    p_pure: int | None
    p_18k: int | None
    p_14k: int | None

    def key(self) -> tuple[str, int | None, int | None, int | None, int | None]:
        return (self.date, self.s_pure, self.p_pure, self.p_18k, self.p_14k)


_INT_RE = re.compile(r"[^\d]")


def _to_int(text: str) -> int | None:
    text = (text or "").strip()
    if not text:
        return None
    digits = _INT_RE.sub("", text)
    return int(digits) if digits else None


def parse_tabulator_rows_from_html(html: str) -> list[GoldRow]:
    soup = BeautifulSoup(html, "lxml")
    table = soup.select_one("#example-table.tabulator")
    if table is None:
        raise ValueError("Could not find Tabulator root: #example-table.tabulator")

    rows: list[GoldRow] = []
    for row in table.select(".tabulator-tableHolder .tabulator-table .tabulator-row"):
        cells = {}
        for cell in row.select(".tabulator-cell[tabulator-field]"):
            field = (cell.get("tabulator-field") or "").strip()
            cells[field] = cell.get_text(strip=True)

        if "date" not in cells:
            continue

        rows.append(
            GoldRow(
                date=cells.get("date", ""),
                s_pure=_to_int(cells.get("s_pure", "")),
                p_pure=_to_int(cells.get("p_pure", "")),
                p_18k=_to_int(cells.get("p_18k", "")),
                p_14k=_to_int(cells.get("p_14k", "")),
            )
        )

    if not rows:
        raise ValueError("No rows found under #example-table. Is the table rendered yet?")

    return rows


def _dedupe_keep_order(rows: Iterable[GoldRow]) -> list[GoldRow]:
    seen: set[tuple[str, int | None, int | None, int | None, int | None]] = set()
    out: list[GoldRow] = []
    for r in rows:
        k = r.key()
        if k in seen:
            continue
        seen.add(k)
        out.append(r)
    return out


def scrape_from_url(url: str, limit: int) -> list[GoldRow]:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC

    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(options=options)
    driver.get(url)

    wait = WebDriverWait(driver, 30)
    wait.until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "#example-table.tabulator .tabulator-row")
        )
    )

    collected: list[GoldRow] = []
    try:
        while len(_dedupe_keep_order(collected)) < limit:
            html = driver.page_source
            collected.extend(parse_tabulator_rows_from_html(html))
            collected = _dedupe_keep_order(collected)
            if len(collected) >= limit:
                break

            # Next 버튼 찾기
            next_buttons = driver.find_elements(
                By.CSS_SELECTOR,
                '.tabulator-footer .tabulator-page[data-page="next"]',
            )
            if not next_buttons:
                break

            next_btn = next_buttons[0]
            # disabled 여부는 class 또는 disabled 속성으로 체크
            classes = next_btn.get_attribute("class") or ""
            disabled_attr = next_btn.get_attribute("disabled")
            if "disabled" in classes or disabled_attr is not None:
                break

            next_btn.click()
            wait.until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "#example-table.tabulator .tabulator-row")
                )
            )
    finally:
        driver.quit()

    return collected[:limit]


def save_to_excel(rows: list[GoldRow], out_path: Path) -> None:
    df = pd.DataFrame([r.__dict__ for r in rows])
    df.to_excel(out_path, index=False)


def main() -> int:
    parser = argparse.ArgumentParser()
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--url", help="Page URL that contains #example-table (Tabulator).")
    src.add_argument("--html", help="Local HTML file path (saved page source).")
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--out", default="gold_prices.xlsx")
    args = parser.parse_args()

    limit = max(1, int(args.limit))
    out_path = Path(args.out).resolve()

    if args.url:
        rows = scrape_from_url(args.url, limit=limit)
    else:
        html_path = Path(args.html).resolve()
        rows = parse_tabulator_rows_from_html(html_path.read_text(encoding="utf-8", errors="ignore"))
        rows = _dedupe_keep_order(rows)[:limit]

    save_to_excel(rows, out_path)
    print(f"Saved {len(rows)} rows -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

