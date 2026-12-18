# Beonux: Architecture & Implementation Plan

**Beonux is an atomic, tamper-evident, Rust-first Linux workstation OS combining CachyOS microarchitecture-optimised packages and kernels with a minimal Wayland desktop (`niri` + `dux-shell` + `dux-greeter` + `kitty`), assembled reproducibly with `mkosi`, verified at boot via Secure Boot UKIs and `dm-verity`, and updated atomically via `systemd-sysupdate` from GitHub Releases.**

---

## 1. Design Principles & Non-Goals

| Goal | Architectural Mechanism |
| :--- | :--- |
| **Maximum Speed** | CachyOS `x86-64-v3`, `x86-64-v4`, and `znver4` binary repos; `linux-cachyos` (BORE scheduler, Clang ThinLTO, AutoFDO/Propeller); EROFS read-only root with LZ4HC compression; `zram` swap; zero desktop bloat. |
| **Stability on Latest Kernels** | Immutable A/B partitions (`systemd-sysupdate`) with `systemd-boot` boot counting (`systemd-bless-boot`). If a new kernel or compositor build fails to reach the graphical target, the machine automatically rolls back to the previous verified slot on reboot. |
| **Ultra-Secure by Default** | Full chain of trust from UEFI Secure Boot through signed UKIs to `dm-verity` block-level integrity; LUKS2 + TPM2 encrypted user data; AppArmor + Landlock + Yama + Lockdown LSM stack; default-deny `nftables`; DNS-over-TLS (`systemd-resolved`); rootless containers/Flatpak for user apps. |
| **Minimal, Opinionated Desktop** | Solely `niri` (Rust scrollable-tiling Wayland compositor), `dux-shell` (Qt Quick/Quickshell + Go Material 3 shell), `dux-greeter` (`greetd`, Rust), `kitty` terminal, and essential Wayland plumbing (`xwayland-satellite`, portals, PipeWire). No Xorg server, no GNOME/KDE suites, no display-manager bloat. |
| **Rust-First Userland** | Memory-safe Rust replacements across the OS: `niri`, `greetd`, `xwayland-satellite`, `sudo-rs` (replaces C `sudo`), `ntpd-rs` with NTS (cryptographically authenticated time), `uutils-coreutils`, and modern Rust CLI tools (`eza`, `bat`, `ripgrep`, `fd`, `dust`, `procs`, `sd`, `bottom`, `helix`, `yazi`, `zoxide`, `starship`, `git-delta`, `tealdeer`, `ouch`). |

**Non-goals for v1:**
- Supporting 32-bit or pre-AVX2 (`x86-64-v1`/`v2`) CPUs.
- Supporting `pacman -Syu` mutation of the host OS (mutable state lives in `/etc`, `/var`, `/home`, or optional `systemd-sysext` layers).
- Bundling browsers, office suites, or IDE toolchains in the base image (users install GUI apps via Flatpak and dev environments via rootless `podman`/`distrobox`).

---

## 2. Partition Layout & Atomic Updates

Generated at build time and provisioned on target disks by `systemd-repart`:

| Partition | Type / FS | Size | Encryption / Integrity | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `esp` | FAT32 | 2 GiB | Signed PE binaries (Secure Boot) | `systemd-boot` and signed UKIs (holds A, B, and rescue entries). |
| `root-a` | EROFS (LZ4HC) | 6 GiB | `dm-verity` data + hash + sig | Active immutable OS image. |
| `root-b` | EROFS (LZ4HC) | 6 GiB | `dm-verity` data + hash + sig | Inactive slot for atomic `systemd-sysupdate` upgrades & instant rollback. |
| `var-data` | Btrfs (zstd:1) | Remaining disk | LUKS2 (AES-XTS-512, Argon2id) + TPM2 | Subvolumes for `/home` and `/var`. |
| *Swap* | `zram` (RAM) | `min(RAM, 16G)` | Volatile in RAM (zero disk leakage) | `zram-generator` with `zstd` compression. |

1. **OTA Delivery (GitHub Releases):** `systemd-sysupdate` polls `https://github.com/sebastienrousseau/beonux/releases/latest/download/` for signed `SHA256SUMS`.
2. **Inactive Slot Write:** New EROFS root image, `dm-verity` hash/sig, and signed UKI are streamed into the inactive slot with `TriesLeft=3`.
3. **Boot Assessment & Rollback:** `systemd-bless-boot.service` marks the slot good on healthy boot; otherwise `systemd-boot` automatically falls back to the previous verified slot.

---

## 3. First-Class Reference Hardware: Geekom A9 (AMD)

| Subsystem | Geekom A9 Hardware | Beonux Enablement |
| :--- | :--- | :--- |
| **CPU** | AMD Zen 5 (full 512-bit AVX-512) | First-class `znver4` build profile (`cachyos-znver4` repos) + `amd-ucode` + `amd_pstate=active` EPP scaling via `power-profiles-daemon`. |
| **GPU & NPU** | AMD RDNA 3.5 (Radeon 890M / 8060S) + XDNA2 | Latest `linux-cachyos` + `mesa` + `vulkan-radeon` (RADV) + `libva-mesa-driver` + early KMS (`amdgpu` in `mkosi-initrd`) + `amdxdna`. |
| **Wireless** | Wi-Fi 7 (802.11be) + Bluetooth 5.4 | Full `linux-firmware` blobs + `iwd` (Wi-Fi 7) + `bluez` / `bluez-utils`. |
| **Ethernet** | Dual 2.5GbE (A9 Max) / Dual 10GbE (A9 Mega) | Latest `linux-cachyos` NIC drivers + `systemd-networkd` automatic link management. |
| **USB4 & Security** | USB4 + AMD fTPM 2.0 + UEFI Secure Boot | `bolt` (USB4 authorization under kernel lockdown), `tpm2-tss` + `systemd-cryptenroll` for fTPM 2.0 LUKS2 sealing, and `fwupd`. |

---

## 4. Phased Implementation Roadmap

- **Phase 0 (Done — `feat/v0.0.1`):** Repository scaffolding (`AGENTS.md`, `SECURITY.md`, `CONTRIBUTING.md`, `GOVERNANCE.md`, `CODE_OF_CONDUCT.md`, `SUPPORT.md`, `docs/adr/README.md`), `mkosi` profiles (`znver4`, `x86-64-v3`, `x86-64-v4`, `nvidia`), `systemd-repart` + `dm-verity`, `systemd-sysupdate` transfers, hardening configs (`mkosi.conf`, `99-beonux-hardening.conf`), `beonux-health.service`, `niri` + `sebastienrousseau/beonux-shell` (`DMS_SHELL_DIR`) + `kitty` + `Files` (`yazi`), `storytold` Craft suite (`wordcraft`, `pdfcraft`, `gridcraft`, `deckcraft`, etc.) + Chrome/Flathub + `chezmoi`/`mise` async hydration, 4K Golden-Ratio Dusk/Porcelain Fold wallpapers, Beonux Ceramic + Symbols icons (29 apps + `ai.storyteller.*` aliases + 17 folders), and `0.0.999` -> `0.1.0` rollover tests.
- **Phase 1 (Done — `znver4`):** Native Zen 5 `mkosi` build + QEMU/KVM + OVMF + `swtpm` + VirtIO-GPU boot verification (`dm-verity: active`, `AppArmor: Yes`, `Firewall: active`, `NTS Time: active`, `0` failed units, `0` user-session errors).
- **Phase 2 (In Progress):** Complete `beonux-shell` visual revamp (greeter, lock screen, launcher, control centre tiles, sound theme, Plymouth BGRT).
- **Phase 3 (M3):** HSM signing, Secure Boot enrolment, LUKS2 + TPM2 (`PCR 7` + signed `PCR 11` policy), and automated A/B `systemd-sysupdate` rollback CI test.
- **Phase 4 (M4):** Installer (`beonux-install`), First-Run assistant (`beonux-firstrun`), 5K AVIF wallpapers, and visual screen-test CI in Dusk & Porcelain.
- **Phase 5 (M5):** Cold-boot, idle power, frame-drop, and `systemd-analyze security` gates on Geekom A9 Max (`v0.0.N` release cadence).

---

## 5. Deep-Dive Asset & Content Audit (Updated 2026-12-18)

| Layer | Current State | Remaining Work (Next `v0.0.N`) |
| --- | --- | --- |
| **Shell (`beonux-shell`)** | `DMS_SHELL_DIR=/usr/share/beonux/shell`; `ReleaseHero`, `AboutTab`, `ChangelogTab`, `SoftwareUpdatesTab`, `PluginsHubHeader`, `PluginBrowser`, `Site.qml`, `VERSION` (`0.0.1`), `CODENAME` (`Dusk`), Ceramic `b` emblem | Customize `ControlCentre`, `Dock`, `Bar`, `Lock`, and `Greeter` QML components to remove all remaining internal DMS identifiers and match Beonux Design System v2 pixel-for-pixel |
| **Wallpapers** | 4K (`3840×2160`) crisp Golden-Ratio Dusk & Porcelain Fold PNGs (`Fill` mode, > 7:1 contrast) | Add 5K (`5120×2880`) AVIF pairs and additional curated Fold variants |
| **Icons (`Beonux` / `Mono`)** | 29 Ceramic app icons + `ai.storyteller.*` aliases + 17 XDG folder/place icons + Symbols (`16`, `24`, `scalable`) | Expand Beonux Symbols to 220 icons (M4) and add custom glyphs for third-party apps via `beonux-iconplate` |
| **Default Apps & Dotfiles** | `mimeapps.list` (`Chrome`, `kitty`, `Files`, `wordcraft`, `pdfcraft`, `gridcraft`, `deckcraft`), 18 `storytold` Craft apps, async `beonux-sync-dotfiles.service` (`chezmoi` + `mise` + Chrome) | Pin stable releases as `storytold` promotes nightly builds; bundle `beonux-firstrun` tour |
| **Boot Continuity** | Kernel `quiet splash`, `greetd`, `beonux-health.service` | Add Plymouth BGRT theme (`160×2px` accent line) and 8 freedesktop 48 kHz Opus sounds |
