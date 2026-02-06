

import numpy as np
import pandas as pd
from config import Config

class RiskMetrics:
    
    def compute_log_returns(self, prices):
        """Compute log returns from price series."""
        log_returns = np.log(prices).diff()
        return log_returns.dropna()
    

    def historical_volatility(self, returns):
        """Calculate historical volatility as the standard deviation of returns."""
        return np.std(returns) * np.sqrt(252)  # Annualized volatility
    
    
    def rolling_volatility(self, returns, window=None):
        """Calculate rolling volatility over a specified window."""
        if window is None:
            window=Config.ROLLING_WINDOW_DAYS

        if len(returns) < window:
            print("Not enough data points for rolling volatility calculation. Please provide more data points or a smaller window.")
            return pd.Series([], index=returns.index)
        
        result = []
        for i in range(len(returns)):
            if i < window - 1:
                continue
            result.append(np.std(returns[i-window+1:i+1]) * np.sqrt(252))
        return pd.Series(result, index=returns.index[window-1:])
    

    def ewma_volatility(self, returns, lam=None, warmup=None):
        """Calculate EWMA volatility using recursion."""
        if lam is None or warmup is None:
            lam = Config.EWMA_LAMBDA
            warmup = Config.EWMA_WARMUP_DAYS
        if len(returns) < warmup:
            print("Not enough data points for EWMA volatility calculation. Please provide more data points or a smaller warmup period.")
            return pd.Series([], index=returns.index)
    
        r = np.asarray(returns, dtype=float)
        r = r[np.isfinite(r)]                   # drop the first return which is NaN
        if len(r) <= warmup:
            return np.array([])

        var0 = np.var(r[:warmup], ddof=1)       # initial variance

        def rec(t, var_prev):
            # t is the time index whose sigma_t we are producing
            if t >= len(r):
                return []

            var_t = lam * var_prev + (1 - lam) * (r[t-1] ** 2)
            return [np.sqrt(var_t)] + rec(t + 1, var_t)

        vols = np.array(rec(warmup, var0)) * np.sqrt(252)
        return pd.Series(vols, index=returns.iloc[1:].index[warmup:])
    

    def drawdown(self, prices):
        """Calculate and return the drawdown and max drawdown from a price series."""
        p = np.asarray(prices, dtype=float)
        drawdown = []
        peak = p[0]  # running peak
        for x in p:
            peak = max(peak, x)
            drawdown.append((x - peak) / peak) 
        return pd.Series(drawdown, index=prices.index), float(np.min(drawdown))