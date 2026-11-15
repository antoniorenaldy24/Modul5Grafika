"""Lab 2.4 — Pitfall-Driven Improvement Experiment (Option B: Adding a 3rd Intermediate View).

Studies how adding a third camera view at various intermediate angles to the
buggy 2-view baseline [0, 20] recovers the novel-view PSNR at held-out 190.0 deg.
Demonstrates the relationship between angular view coverage and reconstruction quality.
"""
from __future__ import annotations

import csv
import numpy as np

from nerf_toy import (
    VoxelGrid, ring_camera, generate_rays, sample_points,
    _composite_image, train, psnr, scene_density_color
)

def run_third_view_experiment(
    intermediate_angles=(60.0, 100.0, 140.0, 160.0),
    n_iters=500,
    lr=100.0,
    resolution=12,
):
    print("=== Lab 2.4: 3rd Intermediate View Recovery Experiment ===")
    print(f"Baseline buggy views: [0.0, 20.0] deg")
    print(f"Held-out novel evaluation view: 190.0 deg (opposite side)")
    print(f"Sweeping 3rd view angles: {list(intermediate_angles)}")

    W, H, FOV = 20, 16, 50.0

    # Helper to render ground truth target
    def get_target(angle):
        cam_pos, c2w = ring_camera(angle, radius=3.0, height=1.0)
        origins, dirs = generate_rays(W, H, FOV, cam_pos, c2w)
        pts, _, delta = sample_points(origins, dirs, near=1.0, far=5.0, n_samples=32)
        sig, col = scene_density_color(pts)
        alpha = 1.0 - np.exp(-sig * delta)
        img, _, _ = _composite_image(alpha, col, (1.0, 1.0, 1.0))
        return (cam_pos, c2w), img

    novel_cam, novel_target = get_target(190.0)

    # 1. Baseline 2-view buggy
    views_2 = [get_target(0.0), get_target(20.0)]
    cams_2 = [v[0] for v in views_2]
    targets_2 = [v[1] for v in views_2]

    grid_buggy = VoxelGrid(resolution=resolution, seed=0)
    train(grid_buggy, cams_2, W, H, FOV, targets_2, lr=lr, n_iters=n_iters, log_every=100)
    
    # Evaluate novel view for 2-view
    origins, dirs = generate_rays(W, H, FOV, novel_cam[0], novel_cam[1])
    pts, _, delta = sample_points(origins, dirs, near=1.0, far=5.0, n_samples=32)
    sig, col, _, _ = grid_buggy.forward(pts.reshape(-1, 3))
    sig = sig.reshape(pts.shape[:-1])
    col = col.reshape(pts.shape[:-1] + (3,))
    alpha = 1.0 - np.exp(-sig * delta)
    novel_pred_buggy, _, _ = _composite_image(alpha, col, (1.0, 1.0, 1.0))
    psnr_2view = psnr(novel_pred_buggy, novel_target)
    print(f"\nBaseline 2-view [0, 20] novel (190 deg) PSNR = {psnr_2view:.2f} dB")

    # 2. Sweep 3-view combinations
    results = []
    for ang3 in intermediate_angles:
        views_3 = views_2 + [get_target(ang3)]
        cams_3 = [v[0] for v in views_3]
        targets_3 = [v[1] for v in views_3]

        grid_3 = VoxelGrid(resolution=resolution, seed=0)
        train(grid_3, cams_3, W, H, FOV, targets_3, lr=lr, n_iters=n_iters, log_every=100)

        sig, col, _, _ = grid_3.forward(pts.reshape(-1, 3))
        sig = sig.reshape(pts.shape[:-1])
        col = col.reshape(pts.shape[:-1] + (3,))
        alpha = 1.0 - np.exp(-sig * delta)
        novel_pred_3, _, _ = _composite_image(alpha, col, (1.0, 1.0, 1.0))
        psnr_3view = psnr(novel_pred_3, novel_target)
        gain = psnr_3view - psnr_2view
        print(f"3-view [0, 20, {ang3:5.1f}] novel PSNR = {psnr_3view:5.2f} dB (gain: {gain:+5.2f} dB)")
        results.append((ang3, psnr_3view, gain))

    # Save to CSV
    csv_path = "evidence/lab2/third_view_sweep.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["third_view_angle_deg", "novel_190_psnr_db", "gain_over_2view_db"])
        for ang3, psnr_val, gain in results:
            writer.writerow([f"{ang3:.1f}", f"{psnr_val:.2f}", f"{gain:+.2f}"])
    print(f"\n[ok] Results saved to {csv_path}")

if __name__ == "__main__":
    run_third_view_experiment()
