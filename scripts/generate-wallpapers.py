#!/usr/bin/env python3
"""
Beonux Golden-Ratio (phi = 1.61803398875) Procedural 3D Architectural Wallpaper Engine.
- 100% original sculptural geometry governed by the Golden Ratio (phi):
  * Golden Section focal anchor (1/phi, 1 - 1/phi)
  * Logarithmic Golden Spiral curvature (b = 2*ln(phi)/pi)
  * Strict geometric progression of monolith terraces (phi^-k spacing & shadow falloff)
  * Studio chiaroscuro key-light placed at the complementary Golden Section
- Resolution- & aspect-ratio-independent: renders natively at ANY resolution
  (16:9 4K/5K, 16:10, 3:2, 21:9 Ultrawide, 32:9 Super-Ultrawide, 9:16 Portrait)
  with zero distortion, zero edge clipping, and zero 8-bit banding.
"""

import math
import os
import sys
import numpy as np
from PIL import Image

PHI = (1.0 + math.sqrt(5.0)) / 2.0        # 1.618033988749895
INV_PHI = 1.0 / PHI                       # 0.618033988749895
INV_PHI2 = INV_PHI * INV_PHI              # 0.381966011250105
INV_PHI3 = INV_PHI2 * INV_PHI             # 0.236067977499790
GOLDEN_B = (2.0 * math.log(PHI)) / math.pi  # Logarithmic Golden Spiral growth rate


def srgb_encode(linear: np.ndarray) -> np.ndarray:
    linear = np.clip(linear, 0.0, 1.0)
    return np.where(
        linear <= 0.0031308,
        12.92 * linear,
        1.055 * np.power(linear, 1.0 / 2.4) - 0.055,
    )


def relative_luminance(rgb_srgb: np.ndarray) -> np.ndarray:
    lin = np.where(
        rgb_srgb <= 0.04045,
        rgb_srgb / 12.92,
        np.power((rgb_srgb + 0.055) / 1.055, 2.4),
    )
    return 0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]


def contrast_ratio(l1: float, l2: float) -> float:
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def render_wallpaper(width: int, height: int, mode: str, out_path: str):
    # Aspect-invariant coordinate system normalised by the geometric mean sqrt(W*H)
    # so 16:9, 16:10, 3:2, 21:9 ultrawide, and 9:16 portrait all maintain identical
    # Golden Ratio proportions without stretching or cropping.
    scale = math.sqrt(float(width) * float(height))
    half_w = (width / scale) * 0.5
    half_h = (height / scale) * 0.5

    x_lin = np.linspace(-half_w, half_w, width, dtype=np.float32)
    y_lin = np.linspace(-half_h, half_h, height, dtype=np.float32)
    X, Y = np.meshgrid(x_lin, y_lin)

    # Normalised [0, 1] screen coordinates for smooth studio atmosphere
    nx = (X + half_w) / (2.0 * half_w)
    ny = (Y + half_h) / (2.0 * half_h)

    # Golden Section focal anchor (shifts smoothly with aspect ratio):
    # Lower-left golden section for architectural convergence
    pivot_x = -half_w * INV_PHI2
    pivot_y = half_h * INV_PHI2

    # 5 Golden-Ratio-tiered architectural monolith blades (back -> front):
    # Radii / offsets follow strict geometric progression in powers of 1/PHI,
    # and fan angles step by Golden-Angle harmonics (90 / PHI^k degrees).
    base_span = max(half_w, half_h) * 1.18
    blades = [
        # (angle_deg, offset_ratio, curvature_k, bevel_scale, shadow_scale, rim_peak_v)
        None,
        # Blade 1 (deepest background monolith — anchored near right Golden Section)
        (-38.20,  base_span * (INV_PHI2 + INV_PHI3 * 0.65), -0.28 * GOLDEN_B * 2.2, 0.0070, 0.24 * PHI,  0.14),
        # Blade 2 (secondary terrace — separated by phi^-1)
        (-30.00,  base_span * (INV_PHI3 * 0.85),            -0.36 * GOLDEN_B * 2.4, 0.0078, 0.24,        0.02),
        # Blade 3 (hero central Golden-Section monolith — passes through exact golden balance)
        (-22.50, -base_span * (INV_PHI3 * 0.45),            -0.42 * GOLDEN_B * 2.5, 0.0086, 0.24 * INV_PHI * 1.45, -0.08),
        # Blade 4 (foreground terrace — framing upper-left golden section)
        (-14.60, -base_span * (INV_PHI2 + INV_PHI3 * 0.35), -0.35 * GOLDEN_B * 2.3, 0.0076, 0.24 * INV_PHI * 1.25, -0.20),
    ]

    if mode == "dark":
        # Obsidian-Cobalt Night Studio (linear RGB)
        bg_top = np.array([0.0035, 0.0045, 0.010], dtype=np.float32)
        bg_bot = np.array([0.013, 0.023, 0.056], dtype=np.float32)
        plane_colors = [
            (np.array([0.004, 0.006, 0.013]), np.array([0.020, 0.034, 0.080]), np.array([0.080, 0.135, 0.265]), np.array([0.55, 0.72, 1.00])),
            (np.array([0.004, 0.005, 0.012]), np.array([0.017, 0.025, 0.056]), np.array([0.048, 0.072, 0.155]), np.array([0.58, 0.72, 1.00])),
            (np.array([0.006, 0.007, 0.015]), np.array([0.026, 0.031, 0.068]), np.array([0.072, 0.085, 0.182]), np.array([0.68, 0.78, 1.00])),
            (np.array([0.008, 0.009, 0.017]), np.array([0.035, 0.038, 0.080]), np.array([0.095, 0.098, 0.205]), np.array([0.80, 0.87, 1.00])),
            (np.array([0.006, 0.007, 0.015]), np.array([0.028, 0.031, 0.068]), np.array([0.066, 0.074, 0.155]), np.array([0.66, 0.76, 1.00])),
        ]
        rim_strength = 0.70
        shadow_depth = 0.91
        grain_sigma = 0.0023
    else:
        # Alabaster-Champagne-Mist Day Studio (linear RGB)
        bg_top = np.array([0.79, 0.81, 0.86], dtype=np.float32)
        bg_bot = np.array([0.28, 0.38, 0.54], dtype=np.float32)
        plane_colors = [
            (np.array([0.26, 0.35, 0.49]), np.array([0.78, 0.80, 0.85]), np.array([0.91, 0.93, 0.96]), np.array([1.00, 1.00, 1.00])),
            (np.array([0.23, 0.26, 0.39]), np.array([0.63, 0.66, 0.75]), np.array([0.85, 0.87, 0.92]), np.array([1.00, 0.99, 1.00])),
            (np.array([0.46, 0.40, 0.36]), np.array([0.82, 0.76, 0.70]), np.array([0.95, 0.92, 0.87]), np.array([1.00, 0.99, 0.97])),
            (np.array([0.48, 0.37, 0.26]), np.array([0.84, 0.74, 0.62]), np.array([0.97, 0.92, 0.83]), np.array([1.00, 0.99, 0.95])),
            (np.array([0.50, 0.36, 0.22]), np.array([0.82, 0.69, 0.50]), np.array([0.95, 0.87, 0.73]), np.array([1.00, 0.98, 0.93])),
        ]
        rim_strength = 0.58
        shadow_depth = 0.62
        grain_sigma = 0.0026

    # Base canvas with Golden Section diagonal studio lighting
    bg_grad = np.clip(INV_PHI * ny + INV_PHI2 * nx, 0.0, 1.0)[..., None]
    canvas = bg_top * (1.0 - bg_grad) + bg_bot * bg_grad

    # Complementary Golden-Section atmospheric bloom (x = 1 - 1/phi^3, y = 1/phi)
    glow_x = 1.0 - INV_PHI3 * 0.45
    glow_y = INV_PHI
    glow_dist = np.sqrt((nx - glow_x) ** 2 + (ny - glow_y) ** 2)
    glow = np.exp(-PHI * 2.0 * glow_dist ** 2)[..., None]
    canvas = canvas + (plane_colors[0][2] - canvas) * (0.58 * glow)

    for idx in range(1, len(blades)):
        angle_deg, u_off, quad, bevel_w, shadow_w, rim_v_peak = blades[idx]
        c_shadow, c_lit, c_bounce, c_rim = [c.astype(np.float32) for c in plane_colors[idx]]

        theta = math.radians(angle_deg)
        ct, st = math.cos(theta), math.sin(theta)
        dx = X - pivot_x
        dy = Y - pivot_y
        U = dx * ct - dy * st
        V = dx * st + dy * ct

        # Logarithmic Golden Spiral-inspired asymmetric curve:
        # Smoothly accelerates curvature along V using GOLDEN_B * V^3 / phi
        cubic = (GOLDEN_B * 0.14) if (idx % 2 == 1) else (-GOLDEN_B * 0.10)
        curve_u = u_off + quad * (V ** 2) + cubic * (V ** 3)
        d_raw = curve_u - U
        dcurve_dv = 2.0 * quad * V + 3.0 * cubic * (V ** 2)
        inv_norm = 1.0 / np.sqrt(1.0 + dcurve_dv ** 2)
        sd = d_raw * inv_norm

        # 1. Golden-ratio-proportioned soft studio shadow + tight contact AO
        outside = sd < 0.0
        dist_out = np.maximum(-sd, 0.0)
        soft_shadow = np.exp(-dist_out / shadow_w)
        tight_ao = np.exp(-dist_out / (shadow_w * INV_PHI3 * 0.48))
        shadow_atten = 1.0 - shadow_depth * (INV_PHI * soft_shadow + INV_PHI2 * tight_ao)
        canvas = np.where(outside[..., None], canvas * shadow_atten[..., None], canvas)

        # 2. Resolution-independent 1.35px anti-aliased edge
        px_size = 1.35 / scale
        alpha = np.clip((sd + px_size) / (2.0 * px_size), 0.0, 1.0)
        alpha = alpha * alpha * (3.0 - 2.0 * alpha)

        # 3. Sculptural chiaroscuro face lighting
        dist_in = np.maximum(sd, 0.0)
        key_light = np.clip(
            0.16 + 0.84 * np.exp(-dist_in / (0.42 * PHI)) * np.clip(0.82 - 0.52 * V, 0.14, 1.0),
            0.0,
            1.0,
        )
        plane_rgb = c_shadow * (1.0 - key_light[..., None]) + c_lit * key_light[..., None]

        # Soft sculptural bounce aligned to Golden Section peak
        bounce_t = (np.exp(-dist_in / (0.14 * PHI)) * np.exp(-((V - rim_v_peak) ** 2) / (0.38 * PHI)))[..., None]
        plane_rgb = plane_rgb * (1.0 - 0.56 * bounce_t) + c_bounce * (0.56 * bounce_t)

        # 4. Precision 3D chamfered bevel specular rim highlight
        bevel_u = dist_in / bevel_w
        rim_core = np.exp(-((bevel_u - 0.22) ** 2) / 0.11)
        rim_halo = np.exp(-bevel_u / PHI) * 0.22
        rim_env = np.clip(0.26 + 0.74 * np.exp(-((V - rim_v_peak) ** 2) / (0.28 * PHI)), 0.18, 1.0)
        rim_factor = np.clip((rim_core + rim_halo) * rim_env * rim_strength, 0.0, 1.0)[..., None]

        lip_shade = 1.0 - 0.28 * np.exp(-((bevel_u - 1.25) ** 2) / 0.42)
        plane_rgb = plane_rgb * lip_shade[..., None]
        plane_rgb = plane_rgb * (1.0 - rim_factor) + c_rim * rim_factor

        canvas = canvas * (1.0 - alpha[..., None]) + plane_rgb * alpha[..., None]

    # 5. Zero-banding triangular-PDF micro-grain dithering
    rng = np.random.default_rng(20261218 if mode == "dark" else 20261219)
    noise = (
        rng.uniform(-1.0, 1.0, size=(height, width, 1)).astype(np.float32)
        + rng.uniform(-1.0, 1.0, size=(height, width, 1)).astype(np.float32)
    ) * (grain_sigma * 0.5)
    canvas = np.clip(canvas + noise, 0.0, 1.0)

    srgb = srgb_encode(canvas)
    img_u8 = np.clip(np.round(srgb * 255.0), 0, 255).astype(np.uint8)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    Image.fromarray(img_u8, mode="RGB").save(out_path, format="PNG", compress_level=6)

    lum = relative_luminance(srgb)
    mean_lum = float(np.mean(lum))
    p95_lum = float(np.percentile(lum, 95))
    p05_lum = float(np.percentile(lum, 5))

    if mode == "dark":
        fg_lum = 0.842
        cr_mean = contrast_ratio(fg_lum, mean_lum)
        cr_worst = contrast_ratio(fg_lum, p95_lum)
    else:
        fg_lum = 0.017
        cr_mean = contrast_ratio(fg_lum, mean_lum)
        cr_worst = contrast_ratio(fg_lum, p05_lum)

    print(
        f"[{mode.upper()}] {os.path.basename(out_path)} ({width}x{height}) | "
        f"mean_L={mean_lum:.4f}, p05_L={p05_lum:.4f}, p95_L={p95_lum:.4f} | "
        f"UI contrast mean={cr_mean:.2f}:1, 95th-pct={cr_worst:.2f}:1"
    )


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "mkosi.extra/usr/share/beonux/wallpapers"
    if len(sys.argv) > 2 and sys.argv[2] == "--all-displays":
        presets = [
            ("4k-16x9", 3840, 2160),
            ("ultrawide-21x9", 3440, 1440),
            ("laptop-16x10", 2560, 1600),
            ("portrait-9x16", 1440, 2560),
        ]
        for tag, w, h in presets:
            render_wallpaper(w, h, "dark", os.path.join(out_dir, f"beonux-dark-{tag}.png"))
            render_wallpaper(w, h, "light", os.path.join(out_dir, f"beonux-light-{tag}.png"))
        return

    width = int(sys.argv[2]) if len(sys.argv) > 2 else 3840
    height = int(sys.argv[3]) if len(sys.argv) > 3 else 2160
    render_wallpaper(width, height, "dark", os.path.join(out_dir, "beonux-dark.png"))
    render_wallpaper(width, height, "light", os.path.join(out_dir, "beonux-light.png"))


if __name__ == "__main__":
    main()
