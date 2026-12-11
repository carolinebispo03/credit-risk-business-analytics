from pathlib import Path
from ucimlrepo import fetch_ucirepo

# Local file
folder = Path(__file__).resolve().parents[1] / 'data' / 'raw'
folder.mkdir(parents=True, exist_ok=True)
file = folder / 'uci_credit.csv'

if file.exists():
    print('The raw file already exists. Keeping the local copy.')
else:
    # Get data from UCI
    credit = fetch_ucirepo(id=350)
    df = credit.data.original.copy()

    # Use descriptive column names
    names = {
        'X1': 'LIMIT_BAL',
        'X2': 'SEX',
        'X3': 'EDUCATION',
        'X4': 'MARRIAGE',
        'X5': 'AGE',
        'X6': 'PAY_0',
        'X7': 'PAY_2',
        'X8': 'PAY_3',
        'X9': 'PAY_4',
        'X10': 'PAY_5',
        'X11': 'PAY_6',
        'X12': 'BILL_AMT1',
        'X13': 'BILL_AMT2',
        'X14': 'BILL_AMT3',
        'X15': 'BILL_AMT4',
        'X16': 'BILL_AMT5',
        'X17': 'BILL_AMT6',
        'X18': 'PAY_AMT1',
        'X19': 'PAY_AMT2',
        'X20': 'PAY_AMT3',
        'X21': 'PAY_AMT4',
        'X22': 'PAY_AMT5',
        'X23': 'PAY_AMT6',
        'Y': 'default payment next month',
    }
    df = df.rename(columns=names)

    # Save data
    df.to_csv(file, index=False)
    print(df.shape)
