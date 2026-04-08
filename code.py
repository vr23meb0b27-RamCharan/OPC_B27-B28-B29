import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from google.colab import files # For downloading high-res plots

# 1. SETUP: Professional Styling for Academic Papers
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = [14, 10]

# 2. CONFIGURATION: Spatial Coordinates & Infrastructure Weights
# Weights represent 'Logistics Readiness' (Roads, Power, Commercial Zoning)
infra_weights = {
    'Hanamkonda': 0.95,
    'Kazipet': 0.85,
    'Madikonda': 0.92,
    'Subedari': 0.88
}

# X, Y Coordinates (km) relative to Hanamkonda Core
locations = {
    'Hanamkonda': [0, 0],
    'Kazipet': [-6, -1],
    'Madikonda': [-11, 0.5],
    'Subedari': [-1, -2]
}

# 3. DEMAND SIMULATION: 4-Year Horizon (48 Months)
months = np.arange(1, 49)
np.random.seed(42)
data = []

for m in months:
    h = 450 * (1.015**m) + np.random.randint(-10, 10)  # Core saturation
    k = 180 * (1.04**m) + np.random.randint(-8, 8)     # Steady growth
    ma = 50 * (1.1**m if m > 24 else 1.08**m)         # IT Boom acceleration
    s = 120 * (1.03**m) + np.random.randint(-5, 5)     # Residential stability
    data.append([h, k, ma, s])

df_demand = pd.DataFrame(data, columns=locations.keys(), index=months)

# 4. WEIGHTED CALCULATION FUNCTION (X_opt, Y_opt)
def get_weighted_cog(demand_series):
    # Strategic Weight (w) = Demand * Infra_Weight
    scores = {reg: demand_series[reg] * infra_weights[reg] for reg in locations}
    coords = np.array(list(locations.values()))
    weights = np.array(list(scores.values()))

    # Mathematical X_opt and Y_opt calculation
    x_opt = np.sum(coords[:, 0] * weights) / np.sum(weights)
    y_opt = np.sum(coords[:, 1] * weights) / np.sum(weights)
    return x_opt, y_opt, scores

# Snapshot Data Slices
d2024 = df_demand.iloc[0]
d2026 = df_demand.iloc[23]
d2028 = df_demand.iloc[-1]

# Hub Migration Coordinates
x24, y24, _ = get_weighted_cog(d2024)
x26, y26, _ = get_weighted_cog(d2026)
x28, y28, final_scores = get_weighted_cog(d2028)

# --- VISUALIZATION DASHBOARD ---

# VIS 1: PHASE-WISE BAR CHARTS (Demand Variation)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
pd.DataFrame({'2024': d2024, '2026': d2026}).plot(kind='bar', ax=ax1, color=['#2c3e50', '#3498db'])
ax1.set_title("Phase 1 Variation: Demand Growth (2024-2026)", fontweight='bold')

pd.DataFrame({'2026': d2026, '2028': d2028}).plot(kind='bar', ax=ax2, color=['#3498db', '#e74c3c'])
ax2.set_title("Phase 2 Variation: Demand Forecast (2026-2028)", fontweight='bold')
plt.savefig("demand_variations.png", dpi=300); plt.show()

# VIS 2: PIE CHARTS (Market Share Dynamics)
fig, (ax3, ax4) = plt.subplots(1, 2, figsize=(16, 7))
ax3.pie(d2026, labels=d2026.index, autopct='%1.1f%%', startangle=140, shadow=True, colors=sns.color_palette("Set2"))
ax3.set_title("2026 Market Share (Present)", fontweight='bold')

ax4.pie(d2028, labels=d2028.index, autopct='%1.1f%%', startangle=140, shadow=True,
        colors=sns.color_palette("Set2"), explode=(0,0,0.1,0)) # Highlighting Madikonda growth
ax4.set_title("2028 Forecasted Share (Future)", fontweight='bold')
plt.savefig("market_shares.png", dpi=300); plt.show()

# VIS 3: STRATEGIC HUB GRID (Warehouse Shift)
plt.figure(figsize=(10, 8))
for name, coord in locations.items():
    # Region markers: Simple circles scaled by strategic weight
    plt.scatter(coord[0], coord[1], s=final_scores[name]*0.6, alpha=0.3, color='teal', edgecolors='black')
    plt.text(coord[0], coord[1], name, ha='center', fontweight='bold', fontsize=10)

# The Hub Migration Path
plt.plot([x24, x26, x28], [y24, y26, y28], 'k--', alpha=0.6, label="Shift Path")
plt.scatter(x24, y24, marker='o', s=150, color='black', label='2024 Start')
plt.scatter(x26, y26, marker='s', s=200, color='blue', label='2026 Present')
plt.scatter(x28, y28, marker='p', s=450, color='red', label='2028 Forecast')

plt.title("Visual 3: Warehouse Center of Gravity Migration (2024-2028)", fontsize=14, pad=20)
plt.xlabel("West <--- Distance (km) ---> East", fontsize=12)
plt.ylabel("South <--- Distance (km) ---> North", fontsize=12)
plt.legend(loc='lower left', frameon=True)
plt.grid(True, linestyle=':', alpha=0.5)
plt.savefig("warehouse_shift_grid.png", dpi=300); plt.show()

# DOWNLOAD COMMANDS (Uncomment these in Colab to download for your paper)
# files.download("demand_variations.png")
# files.download("market_shares.png")
# files.download("warehouse_shift_grid.png")

print(f"Calculated Coordinates:\n2026 Hub: ({x26:.2f}, {y26:.2f})\n2028 Hub: ({x28:.2f}, {y28:.2f})")
