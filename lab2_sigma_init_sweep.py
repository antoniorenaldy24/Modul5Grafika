"""Lab 2.4 — Pitfall-Driven Improvement Experiment (Option A: sigma_raw Initialization).

Sweeps initial values of sigma_raw in {-5.0, -2.0, 0.0, 2.0} to empirically
demonstrate the "crushed-gradient" pitfall.
Produces a CSV/table of MSE curves and final PSNR.
Provides an optional --save flag to export the plot for user verification.
"""
from __future__ import annotations

import argparse
import csv
import sys
import numpy as np

from nerf_toy import VoxelGrid, ring_camera, generate_rays, sample_points, _composite_image, train, psnr, scene_density_color

def run_sigma_sweep(
    inits=(-5.0, -2.0, 0.0, 2.0),
    n_iters=300,
    log_every=25,
    resolution=12,
    lr=100.0,
    save_plot=None
):
    print(f"=== Lab 2.4: sigma_raw Initialisation Sweep ===")
    print(f"Sweeping initial sigma_raw values: {list(inits)}")
    print(f"Grid resolution: {resolution}^3, LR: {lr}, Iterations: {n_iters}, log_every: {log_every}")

    W, H, FOV = 20, 16, 50.0
    RING_ANGLES = [0, 45, 90, 135, 180, 225, 270, 315]
    views = [ring_camera(ang, radius=3.0, height=1.0) for ang in RING_ANGLES]

    # Generate synthetic target images from analytic scene
    targets = []
    for cam_pos, c2w in views:
        origins, dirs = generate_rays(W, H, FOV, cam_pos, c2w)
        pts, _, delta = sample_points(origins, dirs, near=1.0, far=5.0, n_samples=32)
        sig, col = scene_density_color(pts)
        alpha = 1.0 - np.exp(-sig * delta)
        img, _, _ = _composite_image(alpha, col, (1.0, 1.0, 1.0))
        targets.append(img)

    results = {}
    curves = {}

    for s_init in inits:
        print(f"\nTraining grid with sigma_init = {s_init:+.1f} ...")
        grid = VoxelGrid(resolution=resolution, seed=0, sigma_init=s_init)
        history = train(
            grid, views, W, H, FOV, targets,
            near=1.0, far=5.0, n_samples=32,
            lr=lr, n_iters=n_iters, log_every=log_every
        )
        
        # Compute final training PSNR
        all_pred = []
        all_tgt = []
        for (cam_pos, c2w), target in zip(views, targets):
            origins, dirs = generate_rays(W, H, FOV, cam_pos, c2w)
            pts, _, delta = sample_points(origins, dirs, near=1.0, far=5.0, n_samples=32)
            flat_shape = pts.shape[:-1]
            sig, col, _, _ = grid.forward(pts.reshape(-1, 3))
            sig = sig.reshape(flat_shape)
            col = col.reshape(flat_shape + (3,))
            alpha = 1.0 - np.exp(-sig * delta)
            img, _, _ = _composite_image(alpha, col, (1.0, 1.0, 1.0))
            all_pred.append(img)
            all_tgt.append(target)
        
        final_psnr = psnr(np.concatenate(all_pred, axis=0), np.concatenate(all_tgt, axis=0))
        
        results[s_init] = {
            "initial_mse": history[0][1],
            "final_mse": history[-1][1],
            "final_psnr": final_psnr,
            "history": history
        }
        curves[s_init] = history
        print(f"  sigma_init = {s_init:+.1f} -> init MSE = {history[0][1]:.5f}, final MSE = {history[-1][1]:.5f}, PSNR = {final_psnr:.2f} dB")

    # Save summary CSV
    csv_path = "evidence/lab2/sigma_init_sweep.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["sigma_init", "initial_mse", "final_mse", "final_train_psnr_db", "softplus_grad_sigmoid"])
        for s_init in inits:
            sigm = 1.0 / (1.0 + np.exp(-s_init))
            writer.writerow([
                f"{s_init:+.1f}",
                f"{results[s_init]['initial_mse']:.5f}",
                f"{results[s_init]['final_mse']:.5f}",
                f"{results[s_init]['final_psnr']:.2f}",
                f"{sigm:.5f}"
            ])
    print(f"\n[ok] Summary saved to {csv_path}")

    # Optional plot generation (invoked by user with --save flag)
    if save_plot:
        try:
            import matplotlib.pyplot as plt
            plt.figure(figsize=(8, 5))
            for s_init in inits:
                hist = curves[s_init]
                iters = [h[0] for h in hist]
                mses = [h[1] for h in hist]
                plt.plot(iters, mses, marker='o', label=f"sigma_init = {s_init:+.1f} (PSNR {results[s_init]['final_psnr']:.1f} dB)")
            plt.title("Lab 2.4: Training MSE vs Iterations for different sigma_raw initialisations")
            plt.xlabel("Iteration")
            plt.ylabel("Train MSE")
            plt.grid(True, linestyle="--", alpha=0.6)
            plt.legend()
            plt.tight_layout()
            plt.savefig(save_plot, dpi=150)
            print(f"[ok] Plot saved to {save_plot}")
            plt.close()
        except ImportError:
            print("[warning] matplotlib not available for plot export.")

    return results

def main():
    parser = argparse.ArgumentParser(description="Sweep sigma_raw initialisation values.")
    parser.add_argument("--save", type=str, default=None, help="Optional path to save plot image")
    parser.add_argument("--iters", type=int, default=300, help="Training iterations per run")
    args = parser.parse_args()

    run_sigma_sweep(
        inits=(-5.0, -2.0, 0.0, 2.0),
        n_iters=args.iters,
        log_every=25,
        save_plot=args.save
    )

if __name__ == "__main__":
    main()
