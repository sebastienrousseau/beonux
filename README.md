# Beonux

An immutable, atomic, Rust-first Linux workstation distribution based on [CachyOS](https://github.com/CachyOS) repositories and kernels, shipping solely [niri](https://github.com/niri-wm/niri), [dux-shell](https://github.com/duxlabs-dev/dux-shell), `dux-greeter`, and `kitty`.

## Design Goals

- **Speed:** CachyOS `znver4` (Zen 4/5 reference tier), `x86-64-v3`, and `x86-64-v4` repositories; `linux-cachyos` (BORE scheduler, Clang ThinLTO); EROFS (LZ4HC) read-only root; `zram` swap.
- **Stability on Latest Kernels:** Immutable A/B partitions updated atomically via `systemd-sysupdate` from GitHub Releases, with `systemd-boot` boot counting and automatic rollback (`systemd-bless-boot`).
- **Security:** UEFI Secure Boot + signed Unified Kernel Images (UKIs) + `dm-verity` block-level root verification + LUKS2/TPM2 encrypted user data + AppArmor/Landlock/Yama/Lockdown LSM stack + default-deny `nftables` + DNS-over-TLS + NTS (`ntpd-rs`) + `sudo-rs`.
- **Rust-First Userland:** `niri`, `greetd`, `xwayland-satellite`, `sudo-rs`, `ntpd-rs`, `uutils-coreutils`, `eza`, `bat`, `ripgrep`, `fd`, `dust`, `procs`, `sd`, `bottom`, `helix`, `yazi`, `zoxide`, `starship`, `git-delta`, `tealdeer`, and `ouch`.
- **Reference Hardware:** First-class out-of-the-box support for the **Geekom A9 (AMD)** (Zen 5, RDNA 3.5 Radeon 890M/8060S, XDNA2 NPU, Wi-Fi 7, Bluetooth 5.4, Dual 2.5GbE/10GbE, USB4, AMD fTPM 2.0).

## Profiles

| Profile | Target | Command |
| :--- | :--- | :--- |
| `znver4` (default) | AMD Zen 4 / Zen 5 (Geekom A9 Max / Mega) | `make build PROFILE=znver4` |
| `x86-64-v3` | Intel Haswell+ / AMD Zen 1-3 | `make build PROFILE=x86-64-v3` |
| `x86-64-v4` | Intel AVX-512 | `make build PROFILE=x86-64-v4` |
| `nvidia` | Optional NVIDIA open kernel modules (`linux-cachyos-nvidia-open`) | `make build PROFILE=znver4,nvidia` |

## Repository Structure

```text
beonux/
├── mkosi.conf                      # Base immutable Arch/CachyOS image config
├── mkosi.profiles/                 # CPU microarchitecture & optional NVIDIA profiles
├── mkosi.repart/                   # Discoverable GPT layout (ESP, dm-verity, EROFS, LUKS2)
├── mkosi.extra/                    # Hardening, sysupdate.d, nftables, niri, greetd, shell
├── mkosi.postinst                  # Image finalisation (services, sudo-rs, AppArmor)
├── packages/dux-greeter/           # Pinned-source reproducible PKGBUILD
├── scripts/                        # Local Linux/Lima build & QEMU/OVMF test scripts
├── docs/IMPLEMENTATION-PLAN.md     # Architecture & phased implementation plan
└── .github/workflows/              # Automated multi-profile builds & GitHub Releases OTA
```

## Quick Start

Building `mkosi` images requires Linux (on macOS, `scripts/build-local.sh` automatically delegates to a Lima or OrbStack Linux VM).

```bash
# 1. Validate configs and scripts
make check

# 2. Build the znver4 (Geekom A9) image
make build PROFILE=znver4

# 3. Boot and test the built image in QEMU (OVMF + VirtIO-GPU)
make test-qemu PROFILE=znver4
```

## Documentation

- [Architecture & Implementation Plan](docs/IMPLEMENTATION-PLAN.md)

## Licence

MIT Licence. See [LICENSE](LICENSE).
