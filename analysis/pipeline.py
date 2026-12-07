"""AGR-01: traceable daily AZMet analysis. No data are generated here."""
from pathlib import Path
from time import perf_counter
import hashlib
import json
import re
import tempfile
import os
import shutil
import numpy as np
import pandas as pd
from scipy.stats import skew
from .visualization import generate_visualizations

STATION = 'az01'
START, END = '2020-01-01', '2024-12-31'
UNITS = {'eto_mm':'mm/day','temp_c':'°C','humidity_pct':'%','solar_mj_m2':'MJ/m²/day','wind_m_s':'m/s'}
ALIASES = {
 'station_id':['meta_station_id'], 'date':['datetime'],
 'eto_mm':['eto_pen_mon'], 'temp_c':['temp_air_meanC'],
 'humidity_pct':['relative_humidity_mean'], 'solar_mj_m2':['sol_rad_total'],
 'wind_m_s':['wind_spd_mean_mps']}
class DataError(ValueError): pass

def norm(x): return re.sub(r'[^a-z0-9%]+','',str(x).lower().replace('²','2'))

def load_dataset(path):
    path=Path(path)
    if not path.is_file(): raise DataError('No dataset found. Place the merged AZMet daily CSV at data/raw/azmet_daily.csv.')
    try: df=pd.read_csv(path,dtype=str,keep_default_na=False,encoding='utf-8-sig')
    except (pd.errors.ParserError,pd.errors.EmptyDataError,UnicodeError,OSError) as e: raise DataError(f'Cannot read CSV: {e}') from e
    if df.empty: raise DataError('The CSV contains no observations.')
    return df

def standardize_data(raw):
    cols=list(raw.columns); mapped={}; qc={}
    for target,aliases in ALIASES.items():
        matches=[c for c in cols if norm(c) in {norm(a) for a in [target,*aliases]}]
        if len(matches)!=1: raise DataError(f'Expected one metric column for {target}; found {matches}. See data dictionary; received {cols}.')
        source=matches[0]; mapped[target]=source
        if target in UNITS:
            i=cols.index(source); expected=f'{target}_qc'
            if expected in cols: qc[target]=expected
            elif i+1<len(cols) and re.fullmatch(r'(qc|flag)(\.\d+)?',str(cols[i+1]).strip(),re.I): qc[target]=cols[i+1]
    df=pd.DataFrame(index=raw.index); errors={}
    for k,c in mapped.items():
        values=raw[c].str.strip(); missing=values.str.lower().isin(['','na','n/a','nan','null','-999','-9999','--'])
        values=values.mask(missing)
        if k=='date':
            v=pd.to_datetime(values,format='%Y-%m-%d',errors='coerce').fillna(pd.to_datetime(values,format='%m/%d/%Y',errors='coerce'))
        elif k=='station_id': v=values.str.lower()
        else: v=pd.to_numeric(values,errors='coerce').replace([np.inf,-np.inf],np.nan)
        errors[k]=int((values.notna() & v.isna()).sum()); df[k]=v
    if 'meta_needs_review' not in raw: raise DataError('Missing required AZMet meta_needs_review quality column.')
    df['review_flag']=raw['meta_needs_review'].str.strip().str.lower()
    for k in UNITS: df[k+'_qc']=''
    return df, errors, mapped, ['meta_needs_review']

def apply_unique_filter(df):
    return df.loc[df.station_id.eq(STATION)&df.date.between(START,END)].copy()

def clean_dataset(df):
    if df.empty: raise DataError('No valid AZMet Tucson (az01) observations in the selected dates.')
    initial=len(df); dup=int(df.duplicated().sum()); df=df.drop_duplicates().copy()
    if df.duplicated(['station_id','date']).any(): raise DataError('Conflicting records for the same station/date; resolve against source before analysis.')
    missing=df[list(UNITS)].isna().sum().astype(int).to_dict()
    bad_missing=df[list(UNITS)].isna().any(axis=1)
    bad_physical=(df.eto_mm<0)|(df.humidity_pct<0)|(df.humidity_pct>100)|(df.solar_mj_m2<0)|(df.wind_m_s<0)
    flag_counts={k:int(df[k+'_qc'].ne('').sum()) for k in UNITS}
    # Provisional policy: exclude nonzero, unknown or missing station review flags.
    flagged=~df.review_flag.isin(['0','false']) | df[[k+'_qc' for k in UNITS]].ne('').any(axis=1)
    keep=~(bad_missing|bad_physical|flagged)
    cleaned=df.loc[keep].sort_values('date').copy()
    cleaned['season']=np.select([cleaned.date.dt.month.isin([6,7,8]),cleaned.date.dt.month.isin([12,1,2])],['Summer','Winter'],default='Other')
    if len(cleaned)<3 or any((cleaned.season==s).sum()<2 for s in ['Summer','Winter']): raise DataError('Need at least three complete records and two observations in each seasonal group.')
    for k in UNITS:
        q1,q3=np.percentile(cleaned[k],[25,75]); iqr=q3-q1
        cleaned[k+'_outlier']=(cleaned[k]<q1-1.5*iqr)|(cleaned[k]>q3+1.5*iqr)
    return cleaned, {'filtered_rows':initial,'duplicate_rows_removed':dup,'missing_by_variable':missing,'missing_rows':int(bad_missing.sum()),'invalid_physical_rows':int(bad_physical.sum()),'qc_flag_rows':int(flagged.sum()),'qc_flags_by_variable':flag_counts,'excluded_after_deduplication':int((~keep).sum()),'final_rows':len(cleaned),'expected_calendar_days':len(pd.date_range(START,END)),'dates_without_clean_record':len(pd.date_range(START,END))-len(cleaned)}

def describe(x):
    a=np.asarray(x,dtype=float); n=len(a); q1,q3=np.percentile(a,[25,75]); sd=np.std(a,ddof=1) if n>1 else np.nan
    return {'n':n,'mean':np.mean(a),'median':np.median(a),'sd':sd,'variance':np.var(a,ddof=1) if n>1 else np.nan,'min':np.min(a),'max':np.max(a),'range':np.ptp(a),'q1':q1,'q3':q3,'iqr':q3-q1,'skewness':skew(a,bias=False) if n>=3 and np.ptp(a)>0 else np.nan,'outliers':int(((a<q1-1.5*(q3-q1))|(a>q3+1.5*(q3-q1))).sum())}

def calculate_statistics(df):
    stats=pd.DataFrame([{'variable':k,'unit':u,**describe(df[k])} for k,u in UNITS.items()]); groups=pd.DataFrame([{'season':s,'variable':k,'unit':u,**describe(df.loc[df.season.eq(s),k])} for s in ['Summer','Winter'] for k,u in UNITS.items()]); corr=df[list(UNITS)].corr(method='pearson'); return stats,groups,corr

def interpretations(stats,groups,corr):
    eto=stats.set_index('variable').loc['eto_mm']; g=groups[groups.variable.eq('eto_mm')].set_index('season'); a,b=g.loc['Summer','mean'],g.loc['Winter','mean']; r=corr.loc['eto_mm','temp_c']; direction='higher' if a>b else 'lower' if a<b else 'equal'
    return {'histogram':f"Mean ETo {eto['mean']:.2f} mm/day; median {eto['median']:.2f}; sample SD {eto['sd']:.2f}. {int(eto['outliers'])} observations flagged by the IQR rule, not automatically removed.", 'heatmap':f"Pearson ETo–temperature r = {r:.3f}." if np.isfinite(r) else 'ETo–temperature correlation undefined for constant data.', 'boxplot':f'Summer mean {a:.2f} mm/day is {direction} than winter mean {b:.2f} mm/day (difference {a-b:+.2f}). This is descriptive, not causal. ETo is derived from weather inputs.', 'trend':'Each frame reveals observed daily ETo through a calendar month; gaps are not interpolated.', 'monthly':'Each frame displays paired observations for one calendar month. Fixed axes allow comparison; association is not causation.'}

def run_analysis(path, output_root, processed_path=None):
    t=perf_counter(); raw=load_dataset(path); std,errors,mapping,qc=standardize_data(raw); filtered=apply_unique_filter(std); df,report=clean_dataset(filtered)
    report.update(raw_rows=len(raw),outside_filter_or_invalid_key=len(raw)-len(filtered),conversion_failures=errors,column_mapping=mapping,qc_columns_present=qc,source_sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest(),station=STATION,start=START,end=END,observed_start=str(df.date.min().date()),observed_end=str(df.date.max().date()))
    stats,groups,corr=calculate_statistics(df); notes=interpretations(stats,groups,corr)
    root=Path(output_root); root.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
        dest=Path(tmp)
        for sub in ['static','animations','tables']: (dest/sub).mkdir()
        df.to_csv(dest/'tables/cleaned.csv',index=False); stats.to_csv(dest/'tables/descriptive.csv',index=False); groups.to_csv(dest/'tables/groups.csv',index=False); corr.to_csv(dest/'tables/correlation.csv'); generate_visualizations(df,corr,dest)
        report['processing_seconds']=round(perf_counter()-t,4); report['timing_scope']='CSV load through creation of all plots and numerical CSV exports; excludes publication of final files and browser rendering.'; report['interpretations']=notes
        (dest/'tables/summary.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        for sub in ['static','animations','tables']:
            (root/sub).mkdir(parents=True,exist_ok=True)
            for item in (dest/sub).iterdir(): os.replace(item,root/sub/item.name)
        if processed_path:
            p=Path(processed_path); p.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(root/'tables/cleaned.csv',p)
    return report
