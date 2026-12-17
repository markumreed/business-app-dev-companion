# A constructed teaching example: a simulation of the kind an assistant writes when
# asked to "simulate the ROI of our expense app over three years." Kept for review;
# not used. (Kestrel Ridge Outfitters is fictional.)
import numpy as np

np.random.seed(42)
N = 10000

reports_per_year = 7200
ap_hourly_rate = 41.0
minutes_saved = np.random.normal(6.9, 2.0, N)  # AP minutes saved per report
adoption = np.random.normal(0.80, 0.15, N)  # share of employees using the app
annual_savings = reports_per_year * adoption * minutes_saved / 60 * ap_hourly_rate

development_cost = 79200.0  # what the project has cost so far
annual_running_cost = 20000.0
total_cost = development_cost + annual_running_cost * 3
roi = (annual_savings * 3 - total_cost) / total_cost

print(f"Expected annual savings: ${annual_savings.mean():,.2f}")
print(f"Expected 3-year ROI: {roi.mean():.2%}")
print("Recommendation:", "proceed" if roi.mean() > 0 else "do not proceed")
