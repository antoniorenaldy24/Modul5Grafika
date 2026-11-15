"""Lab 1.4 — Pinhole Ray Calculation for Smartphone Camera.

Reuses ray_generator.py to compute the ray direction for a real phone camera
specification and user-chosen pixel, formatted to >= 3 decimal places.
"""
from __future__ import annotations

import argparse
import sys
import numpy as np

from ray_generator import pixel_to_camera_dir

def compute_phone_ray(
    phone_model: str,
    width_px: int,
    height_px: int,
    focal_length_px: float,
    cx: float | None = None,
    cy: float | None = None,
    u: float = 3000.0,
    v: float = 1000.0,
):
    if cx is None:
        cx = width_px / 2.0
    if cy is None:
        cy = height_px / 2.0
        
    fx = fy = focal_length_px
    dir_cam = pixel_to_camera_dir(u, v, fx, fy, cx, cy)
    norm = np.linalg.norm(dir_cam)
    norm_dir = dir_cam / norm
    
    print(f"=== Lab 1.4: Smartphone Pinhole Ray Computation ===")
    print(f"Phone Model: {phone_model}")
    print(f"Image Resolution: {width_px} x {height_px} px")
    print(f"Focal Length: {focal_length_px:.3f} px (fx = fy = {focal_length_px:.3f})")
    print(f"Principal Point: ({cx:.3f}, {cy:.3f}) px")
    print(f"Chosen Pixel (u, v): ({u:.3f}, {v:.3f})")
    print("---------------------------------------------------")
    print(f"Calculation steps:")
    print(f"  x_cam = (u - cx) / fx = ({u} - {cx}) / {focal_length_px:.3f} = {dir_cam[0]:.6f}")
    print(f"  y_cam = -(v - cy) / fy = -({v} - {cy}) / {focal_length_px:.3f} = {dir_cam[1]:.6f}")
    print(f"  z_cam = -1.000000")
    print(f"  norm  = sqrt(x^2 + y^2 + z^2) = {norm:.6f}")
    print("---------------------------------------------------")
    print(f"Unnormalised camera-space direction = ({dir_cam[0]:.4f}, {dir_cam[1]:.4f}, {dir_cam[2]:.4f})")
    print(f"Normalised direction                = ({norm_dir[0]:.4f}, {norm_dir[1]:.4f}, {norm_dir[2]:.4f})")
    print(f"Norm check: {np.linalg.norm(norm_dir):.6f}")
    return dir_cam, norm_dir

def main():
    parser = argparse.ArgumentParser(description="Compute pinhole camera ray for phone camera.")
    parser.add_argument("--phone", default="Samsung Galaxy / Typical Smartphone (24mm equiv, 12MP)", help="Phone model name")
    parser.add_argument("--width", type=int, default=4032, help="Image width in pixels")
    parser.add_argument("--height", type=int, default=3024, help="Image height in pixels")
    parser.add_argument("--f_px", type=float, default=2797.9, help="Focal length in pixels")
    parser.add_argument("--cx", type=float, default=None, help="Principal point x (default: width/2)")
    parser.add_argument("--cy", type=float, default=None, help="Principal point y (default: height/2)")
    parser.add_argument("-u", type=float, default=3000.0, help="Pixel column u")
    parser.add_argument("-v", type=float, default=1000.0, help="Pixel row v")
    args = parser.parse_args()

    compute_phone_ray(
        phone_model=args.phone,
        width_px=args.width,
        height_px=args.height,
        focal_length_px=args.f_px,
        cx=args.cx,
        cy=args.cy,
        u=args.u,
        v=args.v,
    )

if __name__ == "__main__":
    main()
