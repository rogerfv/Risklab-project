import os
import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta, timezone
from pathlib import Path
from config import Config


class DataFetcher:
    def __init__(self, config: Config):
        self.config = config
        self.path = self.config.DATA_DIR / f"{self.config.ticker}_from_{self.config.start_date}_to_{self.config.end_date}_prices.csv"


    def check_cache(self):
        """ Check if cached data exists and is fresh enough and retrieves it. Return DataFrame or None."""
        

        if not os.path.exists(self.path):
            return None

        # TTL check (freshness)
        ttl_days = self.config.CACHE_TTL_DAYS
        if ttl_days is not None:
            mtime = datetime.fromtimestamp(os.path.getmtime(self.path), tz=timezone.utc)
            now = datetime.now(timezone.utc)
            age = now - mtime

            if age > timedelta(days=ttl_days):
                print(f"Cache expired (age={age.days}d > ttl={ttl_days}d). Refetching…")
                return None

        # Cache is fresh enough -> load
        data = pd.read_csv(self.path, header=[0, 1], index_col=0, skiprows=[2])
        data.index = pd.to_datetime(data.index, format="%Y-%m-%d", errors="raise")
        data.index.name = "Date"
        if data.empty:
            return None

        print(f"Using cached data from {self.path}")
        return data
        

    def clean_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """ Clean and sort data, ensure proper columns exist, return cleaned DataFrame and price column name."""

        # Ensure DatetimeIndex
        if not isinstance(data.index, pd.DatetimeIndex):
            try:
                data.index = pd.to_datetime(data.index, errors="raise")
            except Exception as e:
                raise TypeError("Index must be a DatetimeIndex or convertible to datetime.") from e

        # Sort index
        if not data.index.is_monotonic_increasing:
            data = data.sort_index()

        # Drop duplicated timestamps
        if data.index.has_duplicates:
            data = data[~data.index.duplicated(keep="last")]

        data.columns = [f"{c0}_{c1}" for c0, c1 in data.columns]

        # Find usable columns
        price_col = f'Adj Close_{self.config.ticker}' if f'Adj Close_{self.config.ticker}' in data.columns else None
        vol_col = f'Volume_{self.config.ticker}' if f'Volume_{self.config.ticker}' in data.columns else None
        if price_col is None:
            if f'Close_{self.config.ticker}' in data.columns:
                price_col = f'Close_{self.config.ticker}'

            elif f'Open_{self.config.ticker}' in data.columns:
                price_col = f'Open_{self.config.ticker}'
            
            else:
                    raise KeyError(
                        f"Price column not found. "
                        f"Available columns: {list(data.columns)}"
                    )

        # Drop any columns we don't need
        df = data[[c for c in [price_col, vol_col] if c is not None]].copy()
        if vol_col is not None:
            df[vol_col] = df[vol_col].fillna(0)
        
        # Price column should be numeric and mostly non-missing 
        df.loc[:, price_col] = pd.to_numeric(df[price_col], errors="coerce")

        return df, price_col
    

    def save_to_cache(self, data: pd.DataFrame):
        """ Save DataFrame to CSV cache."""
        data.to_csv(self.path)


    def get_data(self):
        """ Fetch data from cache or yfinance, clean it, and return DataFrame and price column name."""
        data = self.check_cache()

        # If no cache, fetch fresh data
        if data is None:
            try:
                data = yf.download(self.config.ticker, start=self.config.start_date, end=self.config.end_date)
                self.save_to_cache(data) # Save fetched data to cache
                if data.empty:
                    raise ValueError(f"No data could be fetched for {self.config.ticker} in {self.config.start_date}_to_{self.config.end_date}")
            except Exception as e:
                raise ValueError(f"Error fetching data: {e}")

        data, price_col = self.clean_data(data)

        return data, price_col