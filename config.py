
import os
import yfinance as yf
import pandas as pd
from pathlib import Path

class Config:
    ROOT = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()  #get current dir
    DATA_DIR = ROOT / "data"
    REPORTS_DIR = ROOT / "reports"
    DATA_DIR.mkdir(exist_ok=True)     #create directories if missing
    REPORTS_DIR.mkdir(exist_ok=True)
    CACHE_TTL_DAYS = 7   #expire cached data after 7 days
    EWMA_WARMUP_DAYS = 30
    ROLLING_WINDOW_DAYS = 60
    EWMA_LAMBDA = 0.94
    
    def __init__(self):
        self.ticker = None
        self.start_date = None
        self.end_date = None
        

    def validate_ticker(self, ticker: str) -> tuple[bool, str]:
        """Check ticker by attempting to fetch recent data."""
        t = (ticker or "").strip().upper()
        if not t:
            return False, "Empty ticker."

        try:
            # 5d/1d is fast and avoids huge downloads
            hist = yf.Ticker(t).history(period="5d", interval="1d", auto_adjust=False)
        except Exception as e:
            return False, f"Fetch error: {e}"

        if hist is None or hist.empty:
            return False, "No price data returned (invalid ticker)."

        # Sometimes you get rows but NaNs for prices
        last_close = hist["Close"].dropna()
        if last_close.empty:
            return False, "Price history returned but close prices are missing."

        self.ticker = t
        return True, "OK"


    def validate_date(self, date_str: str) -> tuple[bool, str]:
        """Check date format and reject future dates."""
        try:
            dt = pd.to_datetime(date_str)

            # If you want to ignore time-of-day and only compare dates, use .normalize()
            today = pd.Timestamp.now(tz=dt.tz).normalize() if getattr(dt, "tzinfo", None) else pd.Timestamp.now().normalize()
            dt_day = dt.normalize()

            if dt_day > today:
                return False, f"Invalid date format: future dates are not possible ({dt_day.date()})"

            return True, "OK"
        except Exception as e:
            return False, f"Invalid date format: {e}"

    '''
    def validate_date(self, date_str: str) -> tuple[bool, str]:
        """Check date format."""
        try:
            pd.to_datetime(date_str)
            return True, "OK"
        except Exception as e:
            return False, f"Invalid date format: {e}"
    '''    

    def validate_date_range(self, start_date: str, end_date: str) -> tuple[bool, str]:
        """Check that start_date is before end_date."""
        try:
            sd = pd.to_datetime(start_date, errors="raise")
            ed = pd.to_datetime(end_date, errors="raise")
            if sd >= ed:
                return False, "Start date must be before end date."
            return True, "OK"
        except Exception as e:
            return False, f"Invalid date format: {e}"
        

    def validate_confirmation(self, answer: str) -> tuple[bool, str]:
        """Validate yes/no answer."""
        a = (answer or "").strip().lower()
        if a in ("y", "yes"):
            return True, "OK"
        elif a in ("n", "no"):
            return True, "OK"
        elif a == "":
            return True, "OK"
        else:
            return False, "Please answer 'y' or 'n'."
        

    def validate_advanced_parameters(self, ewma_lambda: float, rolling_window_days: int, ewma_warmup_days: int):
        """Set advanced parameters."""

        if ewma_lambda is None:
            pass  # keep default
        elif 0 < ewma_lambda < 1:
            Config.EWMA_LAMBDA = ewma_lambda
        else:
            return False, "EWMA Lambda must be between 0 and 1."
        
        if rolling_window_days is None:
            pass  # keep default
        elif rolling_window_days > 0:
            Config.ROLLING_WINDOW_DAYS = rolling_window_days
        else:
            return False, "Rolling Window Days must be greater than 0."
            
        if ewma_warmup_days is None:
            pass  # keep default
        elif ewma_warmup_days > 0:
            Config.EWMA_WARMUP_DAYS = ewma_warmup_days
        else:
            return False, "EWMA Warmup Days must be greater than 0."

        return True, "OK"    
        

def prompt_until_valid(prompt: str, validator) -> str:
    """Ask for input until validator(value) returns (True, 'OK')."""
    while True:
        value = input(prompt).strip()
        if value == "":
            return None
        ok, msg = validator(value)
        if ok:
            return value
        print("❌", msg)