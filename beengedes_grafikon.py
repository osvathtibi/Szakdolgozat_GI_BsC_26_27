# -*- coding: utf-8 -*-
"""
Created on Wed Nov 18 16:55:01 2026

@author: Tibi
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

np.random.seed(42)

# ==============================================================================
# 1. VALÓS EMPIRIKUS ADATOK (Birmingham dataset.csv + CNRPark+EXT.csv)
# ==============================================================================
hours = [8, 9, 10, 11, 12, 13, 14, 15, 16]

birm_occ_pct = [27.43, 37.24, 46.61, 54.59, 59.02, 60.51, 60.67, 56.13, 50.16]
cnr_occ_pct  = [12.78, 40.86, 71.17, 75.31, 73.14, 64.74, 65.56, 68.11, 60.94]

lambda_peak_per_min = [14.18, 12.15, 10.65, 9.80, 8.95, 8.40, 8.15, 7.60, 6.80]

# ==============================================================================
# 2. DISZKRÉT ESEMÉNY SZIMULÁCIÓ (DES - M/G/2 sorbanállási modell, 2 beléptető sáv)
# ==============================================================================
def simulate_entry_wait_des(arrival_rate_per_min, mean_service_sec, std_service_sec, n_lanes=2, sim_minutes=60, n_runs=800):
    all_waits = []
    for _ in range(n_runs):
        n_arrivals = np.random.poisson(arrival_rate_per_min * sim_minutes)
        if n_arrivals == 0:
            all_waits.append(mean_service_sec)
            continue
        arrivals = np.sort(np.random.uniform(0, sim_minutes * 60.0, size=n_arrivals))
        services = np.maximum(0.8, np.random.normal(mean_service_sec, std_service_sec, size=n_arrivals))
        
        lane_free_time = np.zeros(n_lanes)
        run_waits = np.zeros(n_arrivals)
        
        for i in range(n_arrivals):
            chosen_lane = np.argmin(lane_free_time)
            start_service = max(arrivals[i], lane_free_time[chosen_lane])
            end_service = start_service + services[i]
            lane_free_time[chosen_lane] = end_service
            run_waits[i] = end_service - arrivals[i]
            
        all_waits.append(np.mean(run_waits))
    return np.mean(all_waits), np.percentile(all_waits, 10), np.percentile(all_waits, 90)

wait_barrier_mean = []
wait_barrier_p10 = []
wait_barrier_p90 = []
wait_anpr_mean = []

for lam in lambda_peak_per_min:
    m_bar, p10_b, p90_b = simulate_entry_wait_des(lam, mean_service_sec=8.5, std_service_sec=2.2, n_lanes=2)
    m_anpr, _, _ = simulate_entry_wait_des(lam, mean_service_sec=2.0, std_service_sec=0.4, n_lanes=2)
    wait_barrier_mean.append(m_bar)
    wait_barrier_p10.append(p10_b)
    wait_barrier_p90.append(p90_b)
    wait_anpr_mean.append(m_anpr)

# ==============================================================================
# 3. KÉTTENGELYES GRAFIKON (Csak az óránkénti számadatok és görbék)
# ==============================================================================
plt.style.use('seaborn-v0_8-whitegrid')
fig, ax1 = plt.subplots(figsize=(11.5, 6.5))

# Bal Y tengely: Átlagos beengedési idő (mp)
l1 = ax1.plot(hours, wait_barrier_mean, marker='s', markersize=7, linewidth=2.8, color='#d95f02',
              label='Hagyományos sorompós beengedési idő (mp, bal tengely)')
ax1.fill_between(hours, wait_barrier_p10, wait_barrier_p90, color='#d95f02', alpha=0.11,
                 label='Sorompós szimulációs ingadozás (P10–P90 sáv)')

l2 = ax1.plot(hours, wait_anpr_mean, marker='o', markersize=7, linewidth=2.8, color='#1b9e77',
              label='Modern kamerás ANPR beengedési idő (mp, bal tengely)')

ax1.set_xlabel('Napszak (óra, 08:00 – 16:00)', fontsize=10.5)
ax1.set_ylabel('Átlagos beengedési idő (másodperc / jármű)', fontsize=10.5, color='#222222')
ax1.set_xticks(hours)
ax1.set_xticklabels([f'{h:02d}:00' for h in hours])
ax1.set_ylim(0, max(wait_barrier_p90) * 1.15)

# Óránkénti várakozási idők (mp) kiírása a görbékhez
for h, wb, wa in zip(hours, wait_barrier_mean, wait_anpr_mean):
    if h == 8:
        ax1.annotate(f'{wb:.1f} mp', xy=(h, wb), xytext=(14, -2), textcoords='offset points', fontsize=8.3, fontweight='bold', color='#a63603')
    elif h == 9:
        ax1.annotate(f'{wb:.1f} mp', xy=(h, wb), xytext=(-22, -13), textcoords='offset points', fontsize=8.3, fontweight='bold', color='#a63603')
    else:
        ax1.annotate(f'{wb:.1f} mp', xy=(h, wb), xytext=(0, 7), textcoords='offset points', ha='center', fontsize=8.3, fontweight='bold', color='#a63603')
    
    ax1.annotate(f'{wa:.1f} mp', xy=(h, wa), xytext=(0, 6), textcoords='offset points', ha='center', fontsize=8.1, fontweight='bold', color='#006d2c')

# Jobb Y tengely: Mindkét parkoló telítettsége külön-külön (%)
ax2 = ax1.twinx()
ax2.grid(False)

l3 = ax2.plot(hours, cnr_occ_pct, marker='^', markersize=7.5, linewidth=2.4, linestyle='--', color='#006d2c',
              label='Kamerás rendszer (CNRPark+EXT) telítettség (%, jobb tengely)')
l4 = ax2.plot(hours, birm_occ_pct, marker='v', markersize=7.5, linewidth=2.4, linestyle=':', color='#a63603',
              label='Sorompós rendszer (Birmingham) telítettség (%, jobb tengely)')

ax2.fill_between(hours, birm_occ_pct, cnr_occ_pct, where=(np.array(cnr_occ_pct) >= np.array(birm_occ_pct)),
                 color='#1b9e77', alpha=0.10, label='Kamerás rendszer telítettségi többlete')

ax2.set_ylabel('Átlagos telítettségi ráta (%)', fontsize=10.5, color='#1f4e78')
ax2.tick_params(axis='y', labelcolor='#1f4e78')
ax2.set_ylim(0, 105)

# Óránkénti telítettségi százalékok kiírása átfedés nélkül
for h, occ_c, occ_b in zip(hours, cnr_occ_pct, birm_occ_pct):
    if h == 8:
        ax2.annotate(f'{occ_c:.1f}%', xy=(h, occ_c), xytext=(-14, -14), textcoords='offset points', fontsize=8.2, fontweight='bold', color='#006d2c')
        ax2.annotate(f'{occ_b:.1f}%', xy=(h, occ_b), xytext=(14, 3), textcoords='offset points', fontsize=8.2, fontweight='bold', color='#a63603')
    elif h == 9:
        ax2.annotate(f'{occ_c:.1f}%', xy=(h, occ_c), xytext=(-14, 7), textcoords='offset points', fontsize=8.2, fontweight='bold', color='#006d2c')
        ax2.annotate(f'{occ_b:.1f}%', xy=(h, occ_b), xytext=(14, -10), textcoords='offset points', fontsize=8.2, fontweight='bold', color='#a63603')
    else:
        ax2.annotate(f'{occ_c:.1f}%', xy=(h, occ_c), xytext=(0, 7), textcoords='offset points', ha='center', fontsize=8.2, fontweight='bold', color='#006d2c')
        ax2.annotate(f'{occ_b:.1f}%', xy=(h, occ_b), xytext=(0, -13), textcoords='offset points', ha='center', fontsize=8.2, fontweight='bold', color='#a63603')

# Egyesített jelmagyarázat
lines = l1 + l2 + l3 + l4
labels = [l.get_label() for l in lines]
ax1.legend(lines, labels, loc='upper right', fontsize=8.3, frameon=True, facecolor='white')

ax1.set_title('Beléptetési idő és a két parkolási rendszer külön-külön mért telítettsége (08:00 – 16:00)',
              fontsize=11.8, fontweight='bold')

plt.tight_layout()
plt.savefig('parking_entry_wait_clean_numbers.png', dpi=300)
plt.show()