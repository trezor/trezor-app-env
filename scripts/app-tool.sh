set -euo pipefail

# Cargo does not apply [env] to standalone commands. Query its
# merged configuration using the dev shell's nightly toolchain.
trezor_firmware=$(cargo -Z unstable-options config get --format json | python3 "$trezor_firmware_resolver")

if [ -n "$trezor_firmware" ]; then
  tool=$(
    TREZOR_FIRMWARE="$trezor_firmware" nix build \
      --impure \
      --no-link \
      --no-write-lock-file \
      --print-out-paths \
      "$trezor_app_env#trezor-app-tool"
  )
else
  # Cache a Nix GC root per platform and trezor-app-env source so published builds skip
  # evaluation on later runs. Local builds above still check for source changes.
  tool="${XDG_CACHE_HOME:-$HOME/.cache}/trezor-app-env/$system/${trezor_app_env##*/}"
  if [ ! -x "$tool/bin/trezor-app-tool" ]; then
    mkdir -p "${tool%/*}"
    TREZOR_FIRMWARE="" nix build \
      --impure \
      --no-write-lock-file \
      --out-link "$tool" \
      "$trezor_app_env#trezor-app-tool"
  fi
fi

exec "$tool/bin/trezor-app-tool" "$@"
