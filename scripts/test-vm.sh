#!/usr/bin/env bash
# Beonux VM Test Harness: QEMU + OVMF (UEFI) + optional swtpm (TPM 2.0) + VirtIO-GPU
# Supports both interactive GUI mode and --headless serial mode for automated CI regression tests.
set -euo pipefail

PROFILE="${1:-znver4}"
MODE="${2:---gui}"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [ "$(uname -s)" = "Darwin" ]; then
    if command -v orb >/dev/null 2>&1; then
        exec orb bash -lc "cd '$ROOT_DIR' && bash scripts/test-vm.sh '$PROFILE' '$MODE'"
    elif command -v limactl >/dev/null 2>&1; then
        VM="${BEONUX_LIMA_VM:-beonux-builder}"
        exec limactl shell "$VM" bash -lc "cd '$ROOT_DIR' && bash scripts/test-vm.sh '$PROFILE' '$MODE'"
    else
        echo "[test-vm] Requires Linux KVM/QEMU (or OrbStack/Lima on macOS)." >&2
        exit 1
    fi
fi

cd "$ROOT_DIR"

QEMU_ARGS=(
    "--profile=${PROFILE}"
    "--vmm=qemu"
    "--ram=4G"
    "--cpus=4"
    "--kvm=yes"
)

if command -v swtpm >/dev/null 2>&1; then
    QEMU_ARGS+=("--tpm=yes")
    echo "[test-vm] swtpm detected: virtual TPM 2.0 enabled."
fi

if [ "$MODE" = "--headless" ]; then
    echo "[test-vm] Booting Beonux (${PROFILE}) headless over serial console for CI regression..."
    QEMU_ARGS+=("--console=native")
    timeout 180 mkosi "${QEMU_ARGS[@]}" vm -- -nographic -serial mon:stdio
else
    echo "[test-vm] Booting Beonux (${PROFILE}) with VirtIO-GPU GUI..."
    QEMU_ARGS+=("--console=gui")
    mkosi "${QEMU_ARGS[@]}" vm
fi
