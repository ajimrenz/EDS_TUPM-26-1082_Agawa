from pathlib import Path
import pandas as pd
root=Path(__file__).resolve().parent/'data/raw'
paths=sorted((root/'annual').glob('AZMet-Tucson-Daily-Data-*.csv'))
if len(paths)!=5: raise SystemExit('Expected five annual CSV files (2020–2024).')
frames=[pd.read_csv(p,dtype=str,keep_default_na=False) for p in paths]
if any(list(f.columns)!=list(frames[0].columns) for f in frames): raise SystemExit('Column mismatch between files.')
pd.concat(frames,ignore_index=True).to_csv(root/'azmet_daily.csv',index=False)
print('Merged',sum(map(len,frames)),'rows')
