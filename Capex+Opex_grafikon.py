# -*- coding: utf-8 -*-
"""
Created on Wed Nov 18 18:20:51 2026

@author: Tibi
"""

import numpy as np
import matplotlib.pyplot as plt

# 1. Alapadatok (1 000 férőhelyes referencia-garázs, 0–10 év)
capex_barrier = 45000.0       # £45,000
opex_barrier = 34000.0        # £34,000 / év

capex_anpr = 112000.0         # £112,000 (4 kapu LPR + 30 belső AI kamera)
opex_anpr = 14500.0           # £14,500 / év

# Időskála: 0-tól 10 évig
t = np.linspace(0, 10, 101)
t_years = np.arange(0, 11)

# Kumulált összköltség (TCO = CapEx + t * OpEx)
tco_barrier = capex_barrier + t * opex_barrier
tco_anpr = capex_anpr + t * opex_anpr
tco_barrier_yr = capex_barrier + t_years * opex_barrier
tco_anpr_yr = capex_anpr + t_years * opex_anpr

# Metszéspont számítása
breakeven_cost = (capex_anpr - capex_barrier) / (opex_barrier - opex_anpr)
cross_cost_val = capex_barrier + breakeven_cost * opex_barrier

# Ábra generálása
plt.style.use('seaborn-v0_8-whitegrid')
fig, ax = plt.subplots(figsize=(10.5, 6.2))

ax.plot(t, tco_barrier / 1000.0, linewidth=2.8, color='#d95f02', label='Hagyományos sorompós rendszer')
ax.plot(t_years, tco_barrier_yr / 1000.0, 's', color='#d95f02', markersize=7)

ax.plot(t, tco_anpr / 1000.0, linewidth=2.8, color='#1b9e77', label='Modern kamerás rendszer (ANPR+AI)')
ax.plot(t_years, tco_anpr_yr / 1000.0, 'o', color='#1b9e77', markersize=7)

ax.scatter([breakeven_cost], [cross_cost_val / 1000.0], color='#e7298a', s=110, zorder=5)
ax.axvline(breakeven_cost, color='#e7298a', linestyle='--', linewidth=1.6,
           label=f'Költségoldali metszéspont (~{breakeven_cost:.2f}. év)')

ax.fill_between(t, tco_barrier / 1000.0, tco_anpr / 1000.0, where=(t <= breakeven_cost),
                color='#d95f02', alpha=0.12, label='Magasabb induló kamerás CapEx (£112k vs. £45k)')
ax.fill_between(t, tco_barrier / 1000.0, tco_anpr / 1000.0, where=(t >= breakeven_cost),
                color='#1b9e77', alpha=0.15, label='Fenntartási költségmegtakarítás (OpEx előny)')

# Kizárólag az összegek kiírása a 0. évnél, a metszéspontnál, az 5. évnél és a 10. évnél
# 0. év:
ax.annotate('£112k', xy=(0, 112), xytext=(0, 10), textcoords='offset points',
            ha='center', fontsize=9.5, fontweight='bold', color='#006d2c')
ax.annotate('£45k', xy=(0, 45), xytext=(0, -16), textcoords='offset points',
            ha='center', fontsize=9.5, fontweight='bold', color='#a63603')

# Metszéspont (~3.44. év):
ax.annotate(f'£{cross_cost_val/1000:.1f}k', xy=(breakeven_cost, cross_cost_val / 1000.0),
            xytext=(12, -16), textcoords='offset points',
            ha='left', fontsize=9.5, fontweight='bold', color='#980043')

# 5. év:
ax.annotate(f'£{tco_barrier_yr[5]/1000:.1f}k', xy=(5, tco_barrier_yr[5] / 1000.0),
            xytext=(0, 10), textcoords='offset points',
            ha='center', fontsize=9.5, fontweight='bold', color='#a63603')
ax.annotate(f'£{tco_anpr_yr[5]/1000:.1f}k', xy=(5, tco_anpr_yr[5] / 1000.0),
            xytext=(0, -16), textcoords='offset points',
            ha='center', fontsize=9.5, fontweight='bold', color='#006d2c')

# 10. év:
ax.annotate(f'£{tco_barrier_yr[10]/1000:.0f}k', xy=(10, tco_barrier_yr[10] / 1000.0),
            xytext=(0, 10), textcoords='offset points',
            ha='center', fontsize=9.5, fontweight='bold', color='#a63603')
ax.annotate(f'£{tco_anpr_yr[10]/1000:.0f}k', xy=(10, tco_anpr_yr[10] / 1000.0),
            xytext=(0, -16), textcoords='offset points',
            ha='center', fontsize=9.5, fontweight='bold', color='#006d2c')

ax.set_title('Kumulált összköltség – TCO (CapEx + OpEx, 0–10. év, 1 000 férőhely)', fontsize=12.5, fontweight='bold')
ax.set_xlabel('Üzemeltetési idő (év, 0 = beruházás pillanata)', fontsize=10.5)
ax.set_ylabel('Kumulált összköltség (ezer £)', fontsize=10.5)
ax.set_xticks(t_years)
ax.set_xlim(-0.4, 10.5)
ax.set_ylim(0, 425)
ax.legend(loc='upper left', fontsize=9, frameon=True, facecolor='white')

plt.tight_layout()
plt.savefig('parking_tco_clean_values.png', dpi=300)
plt.show()