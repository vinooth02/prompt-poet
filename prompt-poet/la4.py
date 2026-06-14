import numpy as np
from statistics import multimode

# --- Input ---
n = int(input("Enter number of observations: "))

values, freqs = [], []
print("Enter each data value and its frequency:")
for i in range(n):
    v = float(input(f"  data Value {i+1}: "))
    f = int(input(f"  Frequency of {int(v)}: "))
    values.append(v)
    freqs.append(f)

# Expand according to frequencies (easy to compute everything from this)
data = np.repeat(values, freqs)      # e.g. [10,10,10,20,20,...]

# --- Central tendency & dispersion ---
mean = data.mean()
median = np.median(data)
modes = multimode(data)              # may return multiple modes
mode_str = ", ".join(str(m) for m in modes)

range_ = data.max() - data.min()
variance = data.var()                # population variance
std_dev = data.std()
mean_dev = np.mean(np.abs(data - mean))
q1, q3 = np.percentile(data, [25, 75])
quartile_dev = (q3 - q1) / 2

# --- Output (formatted) ---
print("\n===== RESULTS =====")
print(f"Mean = {mean:.2f}")
print(f"Median = {median:.2f}")
print(f"Mode = {mode_str}")
print(f"Range = {range_:.2f}")
print(f"Variance = {variance:.2f}")
print(f"Standard Deviation = {std_dev:.2f}")
print(f"Mean Deviation = {mean_dev:.2f}")
print(f"Quartile Deviation = {quartile_dev:.2f}")
