#!/usr/bin/env python3
import csv
import math
from pathlib import Path

KAPPA_MINUTES = 60.0
BETA_NETWORK = 1.0
GAMMA_THREAT = 11.0
MIN_EPOCH_MINUTES = 5.0
MAX_EPOCH_MINUTES = 120.0

def epsilon_opt(alpha: float, rho: float) -> float:
    raw = KAPPA_MINUTES * ((1.0 + BETA_NETWORK * alpha) / (1.0 + GAMMA_THREAT * rho))
    return min(MAX_EPOCH_MINUTES, max(MIN_EPOCH_MINUTES, raw))

def write_csv(path: Path) -> None:
    with path.open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['packet_loss_alpha', 'threat_index_rho', 'epsilon_opt_minutes'])
        for a_i in range(0, 101):
            alpha = a_i / 100.0
            for r_i in range(0, 101):
                rho = r_i / 100.0
                writer.writerow([f'{alpha:.2f}', f'{rho:.2f}', f'{epsilon_opt(alpha, rho):.4f}'])

def write_key_points(path: Path) -> None:
    points = [
        ('stable_network_low_threat', 0.0, 0.0),
        ('poor_network_low_threat', 1.0, 0.0),
        ('stable_network_high_threat', 0.0, 1.0),
        ('poor_network_high_threat', 1.0, 1.0),
        ('balanced_midpoint', 0.5, 0.5),
    ]
    with path.open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['scenario', 'packet_loss_alpha', 'threat_index_rho', 'epsilon_opt_minutes'])
        for name, alpha, rho in points:
            writer.writerow([name, f'{alpha:.2f}', f'{rho:.2f}', f'{epsilon_opt(alpha, rho):.4f}'])

def write_figures() -> None:
    try:
        import matplotlib.pyplot as plt
        import numpy as np
    except Exception as exc:
        print(f'matplotlib unavailable; CSV outputs were generated only: {exc}')
        return

    alphas = np.linspace(0, 1, 101)
    rhos = np.linspace(0, 1, 101)
    A, R = np.meshgrid(alphas, rhos)
    E = np.vectorize(epsilon_opt)(A, R)

    fig = plt.figure(figsize=(8, 5.5))
    ax = fig.add_subplot(111)
    contour = ax.contourf(A, R, E, levels=24, cmap='viridis')
    cbar = fig.colorbar(contour, ax=ax)
    cbar.set_label('Optimal epoch window, epsilon_opt (minutes)')
    ax.set_xlabel('Network packet loss, alpha')
    ax.set_ylabel('Local threat index, rho')
    ax.set_title('Dynamic Revocation Epoch Policy Surface')
    fig.tight_layout()
    fig.savefig('policy_surface.png', dpi=200)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    for rho in [0.0, 0.25, 0.5, 0.75, 1.0]:
        y = [epsilon_opt(alpha, rho) for alpha in alphas]
        ax.plot(alphas, y, label=f'rho={rho:.2f}')
    ax.set_xlabel('Network packet loss, alpha')
    ax.set_ylabel('epsilon_opt (minutes)')
    ax.set_title('Epoch Expansion Under Network Degradation')
    ax.legend(title='Threat index')
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    fig.savefig('policy_lines.png', dpi=200)
    plt.close(fig)

if __name__ == '__main__':
    write_csv(Path('policy_simulation.csv'))
    write_key_points(Path('policy_key_points.csv'))
    write_figures()
    print('wrote policy_simulation.csv, policy_key_points.csv, and any available policy figures')
