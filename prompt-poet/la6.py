import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm, binom, poisson, bernoulli

# Data
data = [2,3,3,4,4,5,5,6,6,7]
mean, var = np.mean(data), np.var(data)
n, p, lam = len(data), 0.5, mean

print("Mean =", mean)
print("Variance =", var)

plt.figure(figsize=(8, 6))

# Normal
x = np.linspace(min(data), max(data), 100)
plt.subplot(2,2,1)
plt.plot(x, norm.pdf(x, mean, np.sqrt(var)), 'r')
plt.title("Normal Distribution")

# Binomial
x = np.arange(n+1)
plt.subplot(2,2,2)
plt.bar(x, binom.pmf(x, n, p), color='b')
plt.title("Binomial Distribution")

# Poisson
x = np.arange(0, max(data)+3)
plt.subplot(2,2,3)
plt.bar(x, poisson.pmf(x, lam), color='g')
plt.title("Poisson Distribution")

# Bernoulli
x = [0,1]
plt.subplot(2,2,4)
plt.bar(x, bernoulli.pmf(x, p), color='orange')
plt.title("Bernoulli Distribution")

plt.tight_layout()
plt.show()
print("\nNormal: Continuous bell-shaped curve.")
print("Binomial: Fixed trials with success probability.")
print("Poisson: Counts of rare events.")
print("Bernoulli: Single trial success/failure.")
 