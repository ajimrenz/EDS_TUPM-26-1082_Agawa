"""Invented records used ONLY to verify software, never research evidence."""
import json
import numpy as np
import pandas as pd
import pytest
from analysis.pipeline import *

@pytest.fixture
def fixture_csv(tmp_path):
    df=pd.DataFrame({'meta_station_id':['az01']*7+['az02'], 'datetime':['1/1/2020','1/2/2020','1/3/2020','6/1/2020','6/2/2020','6/3/2020','6/3/2020','6/4/2020'],'eto_pen_mon':[1,2,3,5,6,7,7,99],'meta_needs_review':[0]*8,'temp_air_meanC':[10,11,12,25,26,27,27,30],'relative_humidity_mean':[75,74,73,45,44,43,43,42],'sol_rad_total':[8,9,10,18,19,20,20,21],'wind_spd_mean_mps':[1,1.1,1.2,1.3,1.4,1.5,1.5,1.6]})
    p=tmp_path/'fixture.csv'; df.to_csv(p,index=False); return p

def test_missing(tmp_path):
    with pytest.raises(DataError,match='No dataset'): load_dataset(tmp_path/'no.csv')
def test_columns():
    with pytest.raises(DataError,match='metric column'): standardize_data(pd.DataFrame({'x':['1']}))
def test_filter_clean(fixture_csv):
    d,e,m,q=standardize_data(load_dataset(fixture_csv)); assert q==['meta_needs_review']
    clean,r=clean_dataset(apply_unique_filter(d)); assert len(clean)==6 and r['duplicate_rows_removed']==1
    assert clean.eto_mm.tolist()==[1,2,3,5,6,7]
def test_stats():
    s=describe([1,2,3]); assert s['mean']==2 and s['median']==2 and s['variance']==1 and s['sd']==1 and s['skewness']==0
    assert np.isnan(describe([1,1,1])['skewness'])
def test_qc_and_invalid(fixture_csv):
    d,*_=standardize_data(load_dataset(fixture_csv)); d.loc[0,'review_flag']='1'; d.loc[3,'humidity_pct']=105
    c,r=clean_dataset(apply_unique_filter(d)); assert len(c)==4 and r['qc_flag_rows']==1 and r['invalid_physical_rows']==1
def test_conflict(fixture_csv):
    d,*_=standardize_data(load_dataset(fixture_csv)); d.loc[6,'eto_mm']=8
    with pytest.raises(DataError,match='Conflicting'): clean_dataset(apply_unique_filter(d))
def test_insufficient(fixture_csv):
    d,*_=standardize_data(load_dataset(fixture_csv))
    with pytest.raises(DataError,match='each seasonal group'): clean_dataset(apply_unique_filter(d).iloc[:3])
def test_full_export(fixture_csv,tmp_path):
    root=tmp_path/'outputs'; r=run_analysis(fixture_csv,root,tmp_path/'processed.csv'); assert r['final_rows']==6
    assert r['raw_rows']==8 and r['expected_calendar_days']==1827
    assert set(p.name for p in (root/'static').glob('*.png'))=={'histogram.png','heatmap.png','boxplot.png'}
    for n in ['trend','monthly']:
        text=(root/'animations'/f'{n}.html').read_text(); assert 'Plotly.addFrames' in text and '"label":"Play"' in text and '"label":"Pause"' in text
    assert json.loads((root/'tables/summary.json').read_text())['final_rows']==6
    assert pd.read_csv(root/'tables/groups.csv').query("variable=='eto_mm'").n.tolist()==[3,3]
