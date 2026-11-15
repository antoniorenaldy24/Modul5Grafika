"""Lab 2.2: Gradient Verification and "Break-it-on-purpose" Experiment.

Tests the finite-difference gradient check with:
1. The correct analytic backward pass (verifying max|err| < 1e-6).
2. A deliberately broken backward pass (dropping the suffix occlusion term
   `suffix + bg_dot`), proving that the test hard-fails on real derivative bugs
   rather than passing vacuously.
"""
from __future__ import annotations

import numpy as np
from nerf_toy import VoxelGrid, render_grid, backward_grid, ring_camera

def run_gradient_check(break_it: bool = False) -> float:
    grid = VoxelGrid(resolution=4, seed=1)
    rng = np.random.default_rng(2)
    grid.sigma_raw = rng.normal(0, 1, size=grid.sigma_raw.shape)
    grid.color_raw = rng.normal(0, 1, size=grid.color_raw.shape)

    W, H, FOV = 4, 3, 50.0
    cam_pos, c2w = ring_camera(30.0, radius=3.0, height=1.0)
    target = np.random.default_rng(4).uniform(0, 1, size=(H, W, 3))

    def loss_and_render():
        image, cache = render_grid(grid, W, H, FOV, cam_pos, c2w, near=1.0, far=5.0, n_samples=8)
        return float(np.sum((image - target) ** 2)), image, cache

    _, image0, cache = loss_and_render()
    d_image = 2.0 * (image0 - target)
    grid.zero_grad()

    if not break_it:
        backward_grid(grid, cache, d_image)
    else:
        # Deliberately broken backward pass: omit the suffix occlusion term!
        # dC/dalpha_i = T_i * c_i (omitting the - (suffix + bg_dot) / (1 - alpha_i) term)
        alpha = cache["alpha"]
        color = cache["color"]
        weights = cache["weights"]
        delta = cache["delta"]
        sigma_raw = cache["sigma_raw"]
        flat_idx = cache["flat_idx"]

        T = weights / np.clip(alpha, 1e-8, None)
        d_color = weights[..., None] * d_image[..., None, :]

        # WRONG FORMULA: Only direct contribution, ignoring occlusion of downstream samples!
        d_alpha_direct = T * (color * d_image[..., None, :]).sum(axis=-1)
        d_alpha_broken = d_alpha_direct

        d_sigma = d_alpha_broken * delta * (1.0 - alpha)
        d_sigma_raw = d_sigma * VoxelGrid._sigmoid(sigma_raw)
        d_color_raw = d_color * color[..., :] * (1.0 - color[..., :])

        grid.accumulate(flat_idx.reshape(-1), d_sigma_raw.reshape(-1), d_color_raw.reshape(-1, 3))

    analytic_sigma_grad = grid.sigma_grad.copy()
    analytic_color_grad = grid.color_grad.copy()

    eps = 1e-4
    max_err = 0.0
    rng2 = np.random.default_rng(5)
    probe_idxs = [tuple(rng2.integers(0, 4, size=3)) for _ in range(6)]

    for idx in probe_idxs:
        orig = grid.sigma_raw[idx]
        grid.sigma_raw[idx] = orig + eps
        lp, _, _ = loss_and_render()
        grid.sigma_raw[idx] = orig - eps
        lm, _, _ = loss_and_render()
        grid.sigma_raw[idx] = orig
        numeric = (lp - lm) / (2 * eps)
        max_err = max(max_err, abs(numeric - analytic_sigma_grad[idx]))

    for idx in probe_idxs:
        for ch in range(3):
            full_idx = idx + (ch,)
            orig = grid.color_raw[full_idx]
            grid.color_raw[full_idx] = orig + eps
            lp, _, _ = loss_and_render()
            grid.color_raw[full_idx] = orig - eps
            lm, _, _ = loss_and_render()
            grid.color_raw[full_idx] = orig
            numeric = (lp - lm) / (2 * eps)
            max_err = max(max_err, abs(numeric - analytic_color_grad[full_idx]))

    return max_err

def main():
    print("=== Lab 2.2: Gradient Verification and Break-It Experiment ===")
    print("\n1. Testing correct analytic backward pass:")
    err_correct = run_gradient_check(break_it=False)
    status_correct = "PASS" if err_correct < 1e-6 else "FAIL"
    print(f"   [{status_correct}] Correct backward max|err| = {err_correct:.2e} (threshold < 1.00e-06)")

    print("\n2. Testing deliberately broken backward pass (omitting suffix occlusion term):")
    err_broken = run_gradient_check(break_it=True)
    status_broken = "FAIL AS EXPECTED (TEST HAS TEETH)" if err_broken >= 1e-6 else "UNEXPECTED PASS"
    print(f"   [{status_broken}] Broken backward max|err| = {err_broken:.2e} (threshold < 1.00e-06)")
    
    if err_broken >= 1e-6:
        print("\n[VERIFIED] The test successfully detected the missing occlusion derivative term.")
        print(f"Error magnitude jumped by factor of {err_broken / err_correct:.1e}x!")
    else:
        raise AssertionError("The test failed to catch the broken gradient!")

if __name__ == "__main__":
    main()
