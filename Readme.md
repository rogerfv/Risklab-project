# RiskLab

## What this project is

RiskLab is a Python project for analyzing market risk of a financial asset using historical price data.

Given a ticker symbol and a date range, the program downloads (or fecthes in cache) daily prices and computes a set of standard risk metrics (returns, volatility, drawdowns, and simple event studies). The goal is not to build a trading system, but to understand and implement the core ideas behind market risk in a clear and transparent way.

This project was developed as part of a Python course in a Data Science master’s program.

---

## What RiskLab does

For a given asset (currently one ticker at a time), RiskLab:

- downloads historical daily price data  
- computes daily returns  
- computes historical (annualized) volatility  
- computes rolling-window volatility  
- computes EWMA volatility using a recursive formula  
- computes drawdowns and maximum drawdown    
- generates plots as a report with the results  

All calculations are implemented explicitly, avoiding “black-box” finance libraries, so the logic behind each metric is easy to follow.

---

## How the project is organized

The code is split by responsibility:

- configuration and validation 
- data fetching  
- computation of risk metrics  
- report and plot generation  
- a main script that handles user input and runs the full analysis  (risklab.py)

This keeps the structure simple and readable while still using object-oriented design where it makes sense.

---

## How to use it

1. Run the main program (risklab.py) from the terminal.
2. When prompted, enter:
   - a ticker symbol (e.g. `SPY`)
   - a start date and an end date in `YYYY-MM-DD` format.
3. The program will:
   - validate the inputs
   - download the price data
   - compute the risk metrics
   - save CSV files, plots, and a summary report to disk

Results are stored locally in dedicated data and report folders.

---

## Methodology (brief)

- **Returns** are computed as simple daily returns.  
- **Volatility** is measured as the standard deviation of returns and annualized using a 252-trading-day convention.  
- **EWMA volatility** is computed recursively using a decay factor (λ = 0.94 by default).  
- **Drawdown** measures the percentage decline from the historical peak price.   

Default parameters follow common practices in market risk analysis.

---

## Dependencies

- Python 3  
- `numpy`  
- `pandas`  
- `matplotlib`  
- `yfinance` 

---

## Disclaimer

This project is for educational purposes only.  
It is **not** intended for real trading or investment decisions.
