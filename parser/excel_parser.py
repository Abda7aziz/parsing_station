import pandas as pd
from  tabulate import tabulate
from utils import Segment
pd.set_option('display.max_colwidth', None)

def extract_excel(path, max_rows: int = 500) -> str:
    """
    Render each sheet as Markdown table, capped to max_rows for performance.
    """
    xls = pd.ExcelFile(path)
    out = []
    for sheet in xls.sheet_names:
        df = xls.parse(sheet).fillna("")
        if len(df) > max_rows:
            df = df.head(max_rows)
        # md = tabulate(df.astype(str).values.tolist(), headers=list(df.columns), tablefmt="pipe")
        for i,row in df[['content_with_headers']].iterrows():
            # print(df.head())
            out.append(Segment(str(row).replace('content_with_headers    ',''),kind='table',meta={'row':i}))
            # out.append(f"\n### Sheet: {sheet}\n{md}\n")
        # print(out)
    return out#[Segment(out, kind="table", meta={"format": "xlsx"})]#normalize_whitespace("\n".join(out))