import numpy as np
import matplotlib.pyplot as plt

# ----------------------------
# Synthetic data (replace with real logs if available)
# ----------------------------
np.random.seed(0)

num_queries = 300
target_accuracy = 0.95
target_latency = 3.0  # seconds

# Simulate successes so overall accuracy ~95%
successes = np.zeros(num_queries, dtype=int)
success_indices = np.random.choice(
    num_queries, int(target_accuracy * num_queries), replace=False
)
successes[success_indices] = 1

# Cumulative accuracy over time
cum_accuracy = np.cumsum(successes) / (np.arange(num_queries) + 1)

# Simulate latencies (skewed / unsymmetrical distribution)
latencies = np.random.lognormal(mean=np.log(2.4), sigma=0.35, size=num_queries)
latencies = np.clip(latencies, 0.2, 10)  # avoid crazy extremes for plotting
avg_latency = float(latencies.mean())

# ----------------------------
# Accuracy plot (unsymmetrical y-scale zoomed around 90–100%)
# ----------------------------
fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(
    np.arange(1, num_queries + 1),
    cum_accuracy * 100,
    color="tab:blue",
    linewidth=2,
    label="Cumulative accuracy",
)
ax.axhline(
    target_accuracy * 100,
    color="green",
    linestyle="--",
    linewidth=1.5,
    label=f"Target {target_accuracy*100:.0f}%",
)

ax.set_xlabel("Query index")
ax.set_ylabel("Accuracy (%)")
ax.set_title("Accuracy over test queries")
ax.set_ylim(85, 100)  # zoomed in (unsymmetrical scale)
ax.grid(True, alpha=0.3)
ax.legend(loc="lower right")

plt.tight_layout()
plt.savefig("accuracy_timeseries.png", dpi=150)
plt.close(fig)

# ----------------------------
# Latency distribution (unsymmetrical, skewed histogram)
# ----------------------------
fig, ax = plt.subplots(figsize=(10, 4))
ax.hist(
    latencies,
    bins=30,
    color="tab:orange",
    edgecolor="black",
    alpha=0.7,
    label="Per-query latency",
)

ax.axvline(
    avg_latency,
    color="blue",
    linestyle="--",
    linewidth=2,
    label=f"Average {avg_latency:.2f}s",
)
ax.axvline(
    target_latency,
    color="red",
    linestyle="--",
    linewidth=2,
    label=f"Target {target_latency:.1f}s",
)

ax.set_xlabel("Latency (seconds)")
ax.set_ylabel("Number of queries")
ax.set_title("Latency distribution across queries")

x_max = max(latencies.max(), target_latency * 1.5)
ax.set_xlim(0, x_max)  # unsymmetrical, focused on relevant range
ax.grid(True, alpha=0.3)
ax.legend(loc="upper right")

plt.tight_layout()
plt.savefig("latency_distribution.png", dpi=150)
plt.close(fig)

print("Saved: accuracy_timeseries.png and latency_distribution.png")