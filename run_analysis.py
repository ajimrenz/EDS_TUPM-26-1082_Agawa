from pathlib import Path
from analysis.pipeline import run_analysis, DataError
if __name__=='__main__':
    root=Path(__file__).resolve().parent
    try:
        result=run_analysis(root/'data/raw/azmet_daily.csv',root/'outputs',root/'data/processed/cleaned.csv')
        print(f"Generated outputs from {result['final_rows']} rows in {result['processing_seconds']} seconds.")
    except DataError as e: raise SystemExit(str(e))
