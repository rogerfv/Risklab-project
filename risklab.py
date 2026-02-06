"""
This project aims to help users with risk management in stock prices.

Given a ticker and a data range, it fetches historical daily stock price data, 
computes daily returns, measures risk using historical/rolling/EWMA volatility and 
max drawdown, and saves a small report.

The project is structured into the following modules:

Config — handles user input and configuration

DataFetcher — downloads and caches prices

RiskMetrics — contains methods for computing vol, ewma, corr, drawdown

ReportGenerartor — creates plots and text file

"""


from config import Config, prompt_until_valid
from datafetcher import DataFetcher
from report import ReportGenerator



# Ask user for input ticker and data range with default values for easier testing
config = Config()

z = prompt_until_valid("Enter a ticker (press Enter for default SPY): ", config.validate_ticker)
config.ticker = "SPY" if z is None else z.strip().upper()

while True:
    x = prompt_until_valid("Enter start date (YYYY-MM-DD) (press Enter for default 2025-01-01): ", config.validate_date)
    config.start_date = "2025-01-01" if x is None else x

    y = prompt_until_valid("Enter end date (YYYY-MM-DD) (press Enter for default 2025-12-31): ", config.validate_date)
    config.end_date   = "2025-12-31" if y is None else y

    ok, msg = config.validate_date_range(config.start_date, config.end_date)
    if ok:
        z = prompt_until_valid(f"Advanced parameters settings? (y/n): ", config.validate_confirmation)
        if z in ("y", "yes"):
            while True:
                try:
                    lam = input(f"Enter EWMA Lambda (0 < lambda < 1) (default {config.EWMA_LAMBDA}): ").strip()
                    lam_val = float(lam) if lam != "" else None

                    rw = input(f"Enter Rolling Window Days (>0) (default {config.ROLLING_WINDOW_DAYS}): ").strip()
                    rw_val = int(rw) if rw != "" else None

                    wu = input(f"Enter EWMA Warmup Days (>0) (default {config.EWMA_WARMUP_DAYS}): ").strip()
                    wu_val = int(wu) if wu != "" else None

                    ok, msg = config.validate_advanced_parameters(lam_val, rw_val, wu_val)
                    if ok:
                        break
                    else:
                        print("❌", msg)
                        print("Try again.\n")
                except ValueError:
                    print("❌ Invalid input type. Please enter numeric values.\n")

        break
    print("❌", msg)
    print("Try again.\n")


fetcher = DataFetcher(config)

# Get the data
data, price_col = fetcher.get_data()

#Generate the report
report = ReportGenerator(data, price_col, config)
report.compute_metrics()
report.plot_price_evolution()
report.plot_logret_distribution()
report.plot_volatility()
report.plot_drawdown()
report.save_summary_and_data()

print(f"✅ Report and plots saved in {report.path}")