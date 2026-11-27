"""Official acquisition, strict validation, immutable raw snapshot."""
from pathlib import Path
import hashlib, json, io, zipfile, urllib.request
from datetime import datetime, timezone
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
URL = 'https://archive.ics.uci.edu/static/public/468/online+shoppers+purchasing+intention+dataset.zip'
COLUMNS = ['Administrative','Administrative_Duration','Informational','Informational_Duration',
           'ProductRelated','ProductRelated_Duration','BounceRates','ExitRates','PageValues',
           'SpecialDay','Month','OperatingSystems','Browser','Region','TrafficType','VisitorType','Weekend','Revenue']
def sha(data):
    return hashlib.sha256(data).hexdigest()
def download():
    folder = ROOT / 'data/raw'
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / 'online_shoppers_intention.csv'
    if path.exists():
        expected = json.loads((folder / 'provenance.json').read_text())['csv_sha256']
        if sha(path.read_bytes()) != expected:
            raise ValueError('Raw snapshot checksum mismatch; restore original data.')
        return path
    with urllib.request.urlopen(URL, timeout=60) as response:
        archive = response.read()
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        raw = z.read('online_shoppers_intention.csv')
    df = pd.read_csv(io.BytesIO(raw))
    validate(df)
    path.write_bytes(raw)
    (folder / 'provenance.json').write_text(json.dumps({
        'dataset_id':468, 'url':URL, 'retrieved_utc':datetime.now(timezone.utc).isoformat(),
        'archive_sha256':sha(archive), 'csv_sha256':sha(raw),
        'doi':'10.24432/C5F88Q', 'license':'CC BY 4.0',
        'note':'Hash pins this retrieved snapshot; UCI does not supply an independent checksum.'
    }, indent=2))
    return path
def validate(df):
    if list(df.columns) != COLUMNS or df.shape != (12330,18):
        raise ValueError('Unexpected official schema or row count')
    if df.isna().any().any():
        raise ValueError('Unexpected missing values')
    for c in ['Revenue','Weekend']:
        if not set(df[c].unique()) <= {True, False}:
            raise ValueError(f'Invalid boolean: {c}')
    if int(df.Revenue.sum()) != 1908:
        raise ValueError('Unexpected target count')
    nums = df.select_dtypes('number')
    if not np.isfinite(nums.to_numpy()).all():
        raise ValueError('Non-finite numeric values')
    if (nums < 0).any().any():
        raise ValueError('Negative numeric values')
    for c in ['BounceRates','ExitRates','SpecialDay']:
        if not df[c].between(0,1).all():
            raise ValueError(f'Out of range: {c}')
    if not set(df.Month) <= set(['Jan','Feb','Mar','Apr','May','June','Jul','Aug','Sep','Oct','Nov','Dec']):
        raise ValueError('Unknown month')
    if not set(df.VisitorType) <= {'New_Visitor','Returning_Visitor','Other'}:
        raise ValueError('Unknown visitor category')
def load():
    df = pd.read_csv(download())
    validate(df)
    return df
