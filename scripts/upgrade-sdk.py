# Upgrade an app's SDK dependencies and environment to the active versions.



import json
import os
from pathlib import Path
import re
import subprocess
import sys
from collections.abc import Mapping
from collections.abc import Sequence

import tomlkit
from tomlkit.exceptions import TOMLKitError


# Keep these versions in sync with the environment and template.
TREZOR_APP_SDK_VERSION = "0.9.0"
TREZOR_APP_BUILD_VERSION = "0.9.0"
TREZOR_APP_CRATES = ("trezor-app-sdk", "trezor-app-build")

# Match the URL assignment, capturing the prefix and trailing semicolon/comment
# so they can be preserved when replacing the quoted URL.
FLAKE_URL = re.compile(
    r'^([ \t]*trezor-app-env\.url\s*=\s*)"(?:[^"\\]|\\.)*"'
    r'([ \t]*;[ \t]*(?:#.*)?)$',
    re.MULTILINE,
)
# Validate a full 40-character lowercase hexadecimal Git revision.
REVISION = re.compile(r"^[0-9a-f]{40}$")
# Validate a local Git file URL or GitHub flake reference with allowed URL characters.
ENV_REFERENCE = re.compile(r"^(?:git\+file:///|github:)[a-zA-Z0-9._~:/?#@!%&=+,-]+$")


def run(command: Sequence[str], *, capture: bool = False) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command, check=True, text=True, capture_output=capture
    )


def update_manifest(text: str) -> str:
    """Update SDK and build dependency versions in the Cargo manifest."""
    manifest = tomlkit.parse(text)
    versions = (TREZOR_APP_SDK_VERSION, TREZOR_APP_BUILD_VERSION)
    for section, name, version in zip(("dependencies", "build-dependencies"), TREZOR_APP_CRATES, versions):
        dependency = manifest.get(section, {}).get(name)
        if isinstance(dependency, str):
            manifest[section][name] = version
        elif isinstance(dependency, Mapping) and "version" in dependency:
            if any(key in dependency for key in ("workspace", "path", "git")):
                raise ValueError(f"{name} must be a crates.io dependency")
            dependency["version"] = version
        else:
            raise ValueError(f"{name} must have an explicit version in [{section}]")
    return tomlkit.dumps(manifest)


def update_config(text: str) -> str:
    """Remove paths redirecting to a local trezor-firmware checkout."""
    config = tomlkit.parse(text)
    env = config.get("env", {})
    if "TREZOR_FIRMWARE" in env:
        del env["TREZOR_FIRMWARE"]
    patches = config.get("patch", {}).get("crates-io", {})
    for name in TREZOR_APP_CRATES:
        if name in patches:
            del patches[name]
    return tomlkit.dumps(config)


def update_flake(text: str, target_env_reference: str) -> str:
    """Replace the trezor-app-env reference in the flake."""
    replacement = lambda match: match.group(1) + json.dumps(target_env_reference) + match.group(2)
    result, count = FLAKE_URL.subn(replacement, text)
    if count != 1:
        raise ValueError("expected exactly one trezor-app-env.url in flake.nix")
    return result


def update_flake_lock() -> None:
    """Update the app's flake lock."""
    run(["nix", "flake", "update", "trezor-app-env"])


def update_cargo_lock() -> None:
    """Update Cargo.lock if needed after checking the Cargo configuration."""
    # Reject firmware settings inherited from another Cargo configuration.
    cargo_config = json.loads(run(
        ["cargo", "-Z", "unstable-options", "config", "get", "--format", "json"],
        capture=True,
    ).stdout)
    if "TREZOR_FIRMWARE" in cargo_config.get("env", {}):
        raise ValueError("another Cargo config sets TREZOR_FIRMWARE; remove it before upgrading")

    # Resolve dependencies and update Cargo.lock if needed.
    run(["cargo", "metadata", "--format-version", "1"], capture=True)


def main() -> None:
    if os.environ.get("TREZOR_FIRMWARE"):
        raise ValueError("unset TREZOR_FIRMWARE before upgrading")

    # Require an identifiable Git revision for the active environment.
    active_env_revision = os.environ.get("TREZOR_APP_ENV_REV", "")
    if not REVISION.fullmatch(active_env_revision):
        raise ValueError("enter a clean trezor-app-env Nix environment first")

    # Accept only supported GitHub or local Git references for the target.
    target_env_reference = (
        os.environ.get("TREZOR_APP_ENV") or f"github:trezor/trezor-app-env/{active_env_revision}"
    )
    if not ENV_REFERENCE.fullmatch(target_env_reference):
        raise ValueError("TREZOR_APP_ENV must be a git+file:///... or github:... reference")

    # Resolve the paths of updated app files.
    manifest_path = Path("Cargo.toml").resolve()
    flake_path = Path("flake.nix")
    config_path = Path(".cargo/config.toml")

    # Read and update the contents of the app files.
    manifest = update_manifest(manifest_path.read_text())
    flake = update_flake(flake_path.read_text(), target_env_reference)
    config = update_config(config_path.read_text()) if config_path.exists() else None

    # Write the prepared changes before updating the lockfiles.
    print("Updating app files; review these changes if validation fails.", flush=True)
    manifest_path.write_text(manifest)
    flake_path.write_text(flake)
    if config is not None:
        config_path.write_text(config)

    # Update the lockfiles for the flake and Cargo dependencies.
    update_flake_lock()
    update_cargo_lock()

    print(f"Upgraded SDK to {TREZOR_APP_SDK_VERSION} and build tools to {TREZOR_APP_BUILD_VERSION}.")
    print("Re-enter nix develop to use the updated app environment.")


if __name__ == "__main__":
    if len(sys.argv) != 1:
        sys.exit("Usage: upgrade-sdk")
    try:
        main()
    except (OSError, ValueError, KeyError, TOMLKitError, subprocess.CalledProcessError) as error:
        if isinstance(error, subprocess.CalledProcessError) and error.stderr:
            print(error.stderr, end="", file=sys.stderr)
        sys.exit(f"upgrade-sdk: {error}")
