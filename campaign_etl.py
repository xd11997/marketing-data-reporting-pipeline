import argparse
from pathlib import Path
import re
import math
import pandas as pd

# 1. Configuration / schema mapping
GROUPS = {
 'report_date': '日期 统计日期 投放日期 统计时间 数据日期',
 'brand': '品牌 品牌名称',
 'product_model': '产品型号 型号 商品型号 推广型号',
 'ad_tactic': '投放形式 推广方式 广告类型 资源类型 广告位 资源位 展示位置 内容类型',
 'spend': '合作费用(元) 费用 消耗 广告消耗(元) 花费(元) 投放费用 合作金额',
 'impressions': '曝光量 曝光次数 曝光',
 'clicks': '点击 点击量 点击数 点击次数 引流点击',
 'orders': '成交量 订单数 转化订单 成交单数 成交订单数 成交笔数 成交订单',
 'gmv': 'GMV', 'posts': '发帖数 发布篇数', 'video_views': '视频播放量',
 'likes': '点赞量', 'comments': '评论量', 'shares': '分享量', 'saves': '收藏量'
}
COLUMN_MAPPING = {raw: target for target, names in GROUPS.items() for raw in names.split()}
SOURCES = {
 'S01': ('Xiaohongshu', 'Influencer Marketing'),
 'S02': ('Douyin', 'Influencer Marketing'),
 'S03': ('Xiaohongshu', 'Paid Social'),
 'S04': ('Douyin', 'Paid Social'),
 'S05': ('Baidu', 'Paid Search'), 'S06': ('JD', 'Paid Search'),
 'S07': ('Tmall', 'Display Advertising'), 'S08': ('SMZDM', 'Sponsored Content')
}
PRODUCTS = {'空调', '热水器', '洗衣机', '洗碗机', '冰箱'}
KEY = ['report_date','brand','product_category','product_model','platform','channel','ad_tactic']
METRICS = list(GROUPS)[4:]
INTERACTIONS = ['likes','comments','shares','saves']
TARGET = KEY + ['spend','impressions','posts','video_views','likes','comments','shares','saves','engagements','clicks','orders','gmv','source_workbook','source_sheet']
MONITOR_KEY = KEY[1:] + ['source_workbook','source_sheet']
STRUCTURAL = {('S01', '达人直播'): {'posts'}}

# 2. Data cleaning: names, dates, types; never fill unknown metrics with zero.
def parse_date(value, year):
    if pd.isna(value):
        return pd.NaT
    match = re.fullmatch(r'(\d{1,2})月(\d{1,2})日', str(value).strip())
    if match:
        value = f'{year}-{match[1]}-{match[2]}'
    return pd.to_datetime(value, errors='raise').normalize()


def clean_sheet(df, year):
    df = df.copy()
    df.columns = df.columns.str.strip()
    unknown = set(df.columns) - COLUMN_MAPPING.keys()
    if unknown:
        raise ValueError(f'Unmapped columns: {unknown}')
    df = df.rename(columns=COLUMN_MAPPING)
    if df.columns.duplicated().any():
        raise ValueError('Multiple source columns map to the same target')
    required = set(list(GROUPS)[:4])
    if required - set(df.columns):
        raise ValueError(f'Missing dimensions: {required - set(df.columns)}')
    df['report_date'] = df['report_date'].map(lambda v: parse_date(v, year))
    for col in ['brand','product_model','ad_tactic']:
        df[col] = df[col].astype('string').str.strip().replace('', pd.NA)
    for col in METRICS:
        if col in df:
            df[col] = pd.to_numeric(df[col], errors='raise')
            if col not in ['spend','gmv']:
                df[col] = df[col].astype('Int64')
    return df

# 3. Transformation: metadata, engagement, target schema.
def transform_sheet(df, file, sheet):
    source = file.stem.split('_')[0]
    df = df.copy()
    df['platform'], df['channel'] = SOURCES[source]
    df['product_category'] = sheet
    df['source_id'] = source
    df['source_workbook'] = file.name
    df['source_sheet'] = sheet
    available = [c for c in INTERACTIONS if c in df.columns]
    # Require every supplied interaction component to be present in a row.
    df['engagements'] = (df[available].sum(axis=1, min_count=len(available))
                         if available else pd.NA)
    df.loc[df['ad_tactic'].isin(['达人直播','直播间推广']), 'engagements'] = pd.NA
    return df.reindex(columns=TARGET)

# 4. Integration and reconciliation against source records.
def integrate(data_path, year=2023):
    frames, expected_metrics = [], {}
    input_rows = 0
    totals = {c: 0.0 for c in METRICS}
    counts = {c: 0 for c in METRICS}
    files = sorted(p for p in Path(data_path).glob('*.xlsx') if not p.name.startswith('~$'))
    ids = [p.stem.split('_')[0] for p in files]
    if sorted(ids) != sorted(SOURCES):
        raise ValueError(f'Expected exactly S01-S08; found {ids}')
    for file in files:
        with pd.ExcelFile(file) as book:
            for sheet in book.sheet_names:
                if sheet not in PRODUCTS:
                    raise ValueError(f'Unexpected sheet: {file.name}/{sheet}')
                raw = book.parse(sheet)
                input_rows += len(raw)
                clean = clean_sheet(raw, year)
                available = [c for c in METRICS if c in clean]
                expected_metrics[(file.name, sheet)] = available
                for c in available:
                    totals[c] += float(clean[c].sum())
                    counts[c] += int(clean[c].count())
                frames.append(transform_sheet(clean, file, sheet))
    result = pd.concat(frames, ignore_index=True)
    if len(result) != input_rows:
        raise ValueError('Row count mismatch')
    for c in METRICS:
        if not math.isclose(float(result[c].sum()), totals[c], rel_tol=1e-10, abs_tol=1e-7) or result[c].count() != counts[c]:
            raise ValueError(f'Metric reconciliation failed: {c}')
    before = sum(float(f['engagements'].sum()) for f in frames)
    if not math.isclose(float(result['engagements'].sum()), before, rel_tol=1e-10, abs_tol=1e-7):
        raise ValueError('Engagement reconciliation failed')
    print(f'Reconciled {input_rows:,} source rows and metric totals.')
    return result, expected_metrics

# 5. Validation: stop on ambiguous keys; flag other issues without imputation.
def validate(df, year):
    missing = df[KEY].isna().any(axis=1)
    duplicate = df.duplicated(KEY, keep=False)
    print(f'Missing keys: {missing.sum()}; duplicate key rows: {duplicate.sum()}')
    if missing.any() or duplicate.any():
        raise ValueError('Resolve missing or duplicate business keys before export.')
    print(f'Negative metric rows: {df[METRICS].lt(0).fillna(False).any(axis=1).sum()}')
    print(f'Unexpected brands: {(~df["brand"].isin(["海尔", "卡萨帝"])).sum()}')
    outside = ~df['report_date'].between(f'{year}-05-22', f'{year}-06-18')
    print(f'Outside campaign period: {outside.sum()}')

# 6. Daily submission monitoring. Yesterday is a heuristic, not a media plan.
def monitor(df, expected_metrics, report_date):
    yesterday = report_date - pd.Timedelta(days=1)
    expected = df.loc[df.report_date.eq(yesterday), MONITOR_KEY].drop_duplicates()
    today = df.loc[df.report_date.eq(report_date)]
    actual = today[MONITOR_KEY].drop_duplicates()
    check = expected.merge(actual, on=MONITOR_KEY, how='left', indicator=True, validate='one_to_one')
    missing = check.loc[check['_merge'].eq('left_only'), MONITOR_KEY].copy()
    missing['report_date'] = report_date
    missing['issue_type'] = 'Missing Record'
    missing['missing_metrics'] = 'Entire record'
    records = []
    for _, row in today.iterrows():
        file, sheet = row['source_workbook'], row['source_sheet']
        excluded = STRUCTURAL.get((file.split('_')[0], row['ad_tactic']), set())
        required = [c for c in expected_metrics[(file, sheet)] if c not in excluded]
        absent = [c for c in required if pd.isna(row[c])]
        if absent:
            record = row[MONITOR_KEY + ['report_date']].to_dict()
            record['issue_type'] = 'Unfilled Record' if len(absent) == len(required) else 'Incomplete Record'
            record['missing_metrics'] = ', '.join(absent)
            records.append(record)
    columns = ['report_date'] + MONITOR_KEY + ['issue_type','missing_metrics']
    followup = pd.concat([missing, pd.DataFrame(records, columns=columns)], ignore_index=True)
    return followup.reindex(columns=columns).sort_values(['source_workbook','source_sheet','product_model','ad_tactic'])

# 7. Full refresh and export. Power BI owns aggregation and DAX.
def main():
    parser = argparse.ArgumentParser(description='Campaign ETL and supplier submission monitoring')
    parser.add_argument('--input', type=Path, default=Path(__file__).parent / 'Haier_618_raw_workbooks')
    parser.add_argument('--output', type=Path, default=Path(__file__).parent / 'output')
    parser.add_argument('--year', type=int, default=2023)
    parser.add_argument('--report-date', required=True, help='Expected submission date, YYYY-MM-DD; not necessarily today')
    args = parser.parse_args()
    report_date = pd.Timestamp(args.report_date).normalize()
    df, expected_metrics = integrate(args.input, args.year)
    validate(df, args.year)
    # Exclude future records in historical simulations.
    df = df.loc[df.report_date.le(report_date)].copy()
    followup = monitor(df, expected_metrics, report_date)
    args.output.mkdir(parents=True, exist_ok=True)
    df.to_excel(args.output / 'unified_campaign_data.xlsx', index=False, sheet_name='Sheet1')
    followup.to_excel(args.output / 'supplier_followup_list.xlsx', index=False)
    print(f'Exported {len(df):,} rows, {len(df.columns)} columns through {report_date.date()}')
    print(followup['issue_type'].value_counts().to_string())
    print('Alerts require supplier confirmation; no automatic Power BI refresh.')

if __name__ == '__main__':
    main()
