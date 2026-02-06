import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from config import Config
from metrics import RiskMetrics


class ReportGenerator:
    def __init__(self, data: pd.DataFrame, price_col: str, config: Config):
        self.data = data
        self.metrics = RiskMetrics()
        self.price_col = price_col
        self.summary = {}
        self.config = config
        self.path = Path(f"{config.REPORTS_DIR}/{config.ticker}_from_{config.start_date}_to_{config.end_date}")
        self.path.mkdir(exist_ok=True)


    def compute_metrics(self):
        """Compute all risk metrics."""
        self.data["LogReturn"] = self.metrics.compute_log_returns(self.data[self.price_col])
        self.data["Drawdown"], self.summary['MaxDrawdown'] = self.metrics.drawdown(self.data[self.price_col])
        self.data["RollingVol"] = self.metrics.rolling_volatility(self.data["LogReturn"])
        self.data["EWMAVol"] = self.metrics.ewma_volatility(self.data["LogReturn"])
        self.summary['HistoricalVol'] = self.metrics.historical_volatility(self.data["LogReturn"])


    def plot_price_evolution(self):
        """Plot the price evolution."""
        plt.figure(figsize=(12, 6))
        plt.plot(self.data[self.price_col], label=f'{self.config.ticker} {self.price_col} Price', color='green')
        plt.title(f"{self.config.ticker} Price Evolution")
        plt.xlabel("Date")
        plt.ylabel(f"{self.price_col} Price (USD)")
        plt.legend()
        plt.grid()
        plt.savefig(self.path / f"{self.config.ticker}_closing_prices.png")

    
    def plot_logret_distribution(self):
        """Plot log return distribution."""
        plt.figure(figsize=(10, 5))
        plt.hist(self.data["LogReturn"].dropna(), bins=50, color='purple', alpha=0.7)
        plt.title(f"{self.config.ticker} Log Return Distribution")
        plt.xlabel("Log Return")
        plt.ylabel("Frequency")
        plt.grid()
        plt.savefig(self.path / f"{self.config.ticker}_logreturn_distribution.png")

        
    def plot_volatility(self):
        """Plot rolling and EWMA volatility."""
        plt.figure(figsize=(12, 6))
        plt.plot(self.data["RollingVol"], label='Rolling Volatility', color='blue')
        plt.plot(self.data["EWMAVol"], label='EWMA Volatility', color='orange')
        plt.title(f"{self.config.ticker} Volatility Measures")
        plt.xlabel("Date")
        plt.ylabel("Volatility")
        plt.legend()
        plt.grid()
        plt.savefig(self.path / f"{self.config.ticker}_volatility.png")


    def plot_drawdown(self):
        """Plot drawdown."""
        plt.figure(figsize=(12, 6))
        plt.plot(self.data["Drawdown"], label='Drawdown', color='red')
        plt.title(f"{self.config.ticker} Drawdown")
        plt.xlabel("Date")
        plt.ylabel("Drawdown")
        plt.legend()
        plt.grid()
        plt.savefig(self.path / f"{self.config.ticker}_drawdown.png")

    def save_summary_and_data(self):
        """Save summary metrics to a text file."""
        # Save summary metrics
        with open(self.path / f"{self.config.ticker}_summary.txt", "w") as f:
            for key, value in self.summary.items():
                f.write(f"{key}: {value}\n")

        # Save processed data
        self.data.to_csv(self.path / f"{self.config.ticker}_data.csv", index=False)