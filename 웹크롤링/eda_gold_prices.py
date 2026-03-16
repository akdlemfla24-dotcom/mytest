from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def _fmt_int(x: float | int) -> str:
    if pd.isna(x):
        return "NA"
    return f"{int(round(float(x))):,}"


def _fmt_float(x: float | int, digits: int = 2) -> str:
    if pd.isna(x):
        return "NA"
    return f"{float(x):,.{digits}f}"


def build_report(df: pd.DataFrame, source_path: str) -> str:
    lines: list[str] = []

    lines.append("## 데이터 출처\n")
    lines.append(f"- **파일**: `{source_path}`")
    lines.append("- **설명**: `https://koreagoldx.co.kr/price/gold` 페이지의 Tabulator 표에서 크롤링한 금 시세\n")
    lines.append("---\n")

    # 1) Structure
    lines.append("## 1) 데이터 구조 점검\n")
    lines.append(f"- **Shape**: {df.shape[0]}행 × {df.shape[1]}열")
    lines.append("- **컬럼 / dtypes**")
    for c in df.columns:
        lines.append(f"  - `{c}`: {df[c].dtype}")
    lines.append("- **결측치(컬럼별)**")
    for c, n in df.isna().sum().items():
        lines.append(f"  - `{c}`: {int(n)}")
    lines.append(f"- **중복 행(전체 행 기준)**: {int(df.duplicated().sum())}\n")
    lines.append("---\n")

    # 2) Date distribution
    lines.append("## 2) 날짜 분포\n")
    if "date" in df.columns:
        dt = pd.to_datetime(df["date"], errors="coerce")
        lines.append(f"- **날짜 파싱 실패(NA)**: {int(dt.isna().sum())}")
        if dt.notna().any():
            lines.append(f"- **날짜 범위**: {dt.min().date()} ~ {dt.max().date()}")
            lines.append(f"- **고유 날짜 수**: {int(dt.nunique())}\n")

            vc = df["date"].value_counts()
            lines.append("### 날짜별 행 개수(요약)\n")
            lines.append(f"- 최소 {int(vc.min())}개 ~ 최대 {int(vc.max())}개")
            lines.append(f"- 2개 이상인 날짜: {int((vc > 1).sum())}개\n")
            lines.append("> 해석: 같은 날짜에 여러 번 고시된 레코드가 다수 포함되어 있음.\n")
        else:
            lines.append("- 날짜 파싱이 전부 실패해서 범위를 계산할 수 없음.\n")
    else:
        lines.append("- `date` 컬럼이 없어 날짜 분석을 건너뜀.\n")
    lines.append("---\n")

    # 3) Numeric describe
    lines.append("## 3) 기초 통계 (가격)\n")
    num_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    if not num_cols:
        lines.append("- 숫자 컬럼이 없어 기술통계를 건너뜀.\n")
    else:
        desc = df[num_cols].describe().T  # count, mean, std, min, 25%, 50%, 75%, max
        for c in num_cols:
            s = desc.loc[c]
            lines.append(f"### `{c}`\n")
            lines.append(f"- count {_fmt_int(s['count'])}")
            lines.append(f"- mean {_fmt_float(s['mean'], 2)}")
            lines.append(f"- std {_fmt_float(s['std'], 2)}")
            lines.append(
                f"- min {_fmt_int(s['min'])} / max {_fmt_int(s['max'])}"
            )
            lines.append(
                f"- Q1 {_fmt_int(s['25%'])} / median {_fmt_int(s['50%'])} / Q3 {_fmt_int(s['75%'])}\n"
            )
    lines.append("---\n")

    # 4) Derived metrics
    lines.append("## 4) 파생 지표 분석\n")
    if {"s_pure", "p_pure"}.issubset(df.columns):
        spread = df["s_pure"] - df["p_pure"]
        lines.append("### 4-1) 스프레드: `s_pure - p_pure`\n")
        sdesc = spread.describe()
        lines.append(f"- 평균 {_fmt_float(sdesc['mean'], 2)}")
        lines.append(f"- 표준편차 {_fmt_float(sdesc['std'], 2)}")
        lines.append(f"- 최소 {_fmt_int(sdesc['min'])} / 최대 {_fmt_int(sdesc['max'])}")
        q1, q2, q3 = spread.quantile([0.25, 0.5, 0.75])
        lines.append(f"- Q1 {_fmt_int(q1)} / 중앙값 {_fmt_int(q2)} / Q3 {_fmt_int(q3)}\n")
        lines.append("#### 분위수(상위 구간 확인)\n")
        for q in [0.90, 0.95, 0.99]:
            lines.append(f"- {int(q*100)}%: {_fmt_int(spread.quantile(q))}")
        lines.append("\n> 해석: 스프레드는 분포가 비교적 좁고, 상위 구간(특히 95% 이상)을 별도 모니터링하기 좋음.\n")
    else:
        lines.append("- `s_pure`, `p_pure` 컬럼이 없어 스프레드를 건너뜀.\n")

    if {"p_18k", "p_14k"}.issubset(df.columns):
        prem = df["p_18k"] - df["p_14k"]
        lines.append("### 4-2) 18K-14K 프리미엄: `p_18k - p_14k`\n")
        pdesc = prem.describe()
        lines.append(f"- 평균 {_fmt_float(pdesc['mean'], 2)}")
        lines.append(f"- 표준편차 {_fmt_float(pdesc['std'], 2)}")
        lines.append(f"- 최소 {_fmt_int(pdesc['min'])} / 최대 {_fmt_int(pdesc['max'])}\n")
    else:
        lines.append("- `p_18k`, `p_14k` 컬럼이 없어 프리미엄을 건너뜀.\n")
    lines.append("---\n")

    # 5) Correlation
    lines.append("## 5) 상관관계(숫자 컬럼)\n")
    if len(num_cols) >= 2:
        corr = df[num_cols].corr(numeric_only=True)
        lines.append("- 상관계수 표(피어슨)\n")
        lines.append("```")
        lines.append(corr.to_string())
        lines.append("```\n")
    else:
        lines.append("- 숫자 컬럼이 2개 미만이라 상관관계를 건너뜀.\n")

    return "\n".join(lines).strip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--in", dest="in_path", default="금시세_100건.xlsx")
    parser.add_argument("--out", dest="out_path", default="EDA_금시세_100건.md")
    args = parser.parse_args()

    in_path = Path(args.in_path).resolve()
    out_path = Path(args.out_path).resolve()

    df = pd.read_excel(in_path)
    report = build_report(df, source_path=str(in_path))
    out_path.write_text(report, encoding="utf-8")
    print(f"Saved EDA report -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

