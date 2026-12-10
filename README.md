# Trezor App Env

This repository provides a development environment for building, debugging, and testing external applications for Trezor hardware wallets.

It also includes an application template and a tool to generate a new app repository from that template.

## How to start

1. Install [Nix](https://nixos.org/download/) and enable the `nix-command` and `flakes` experimental features in your Nix configuration:

   ```ini
   experimental-features = nix-command flakes
   ```

2. Generate a new app repository using the development shell directly from GitHub, without needing a local trezor-app-env checkout:

   ```sh
   nix develop github:cepetr/trezor-app-env --command app-create my-app
   ```

Pass the project folder name as the first argument. The generator prompts for an application ID, display name, and vendor, creates the folder in the current directory, and initializes a Git repository with an initial commit.

**Current limitation:** building still requires a local firmware checkout because the SDK crates and `trezor-app-tool` are not yet published on crates.io. Before generating an app you intend to build, follow
[Use a local firmware checkout](#use-a-local-firmware-checkout) below. To also use a local trezor-app-env Git repository, see
[Use a local trezor-app-env checkout](#use-a-local-trezor-app-env-checkout).

## Build the app

For an app named `my-app`, enter its development shell and build for hardware:

```sh
cd my-app
nix develop
app-tool build --arch armv8m
```

Or build for the emulator:

```sh
app-tool build --emulator
```

## Use a local firmware checkout

If you have a `trezor-firmware` checkout containing the `sdk/crates` directory, set `TREZOR_FIRMWARE` for the development shell before generating the app:

```sh
TREZOR_FIRMWARE=/absolute/path/to/trezor-firmware \
  nix develop github:cepetr/trezor-app-env --command app-create my-app
```

Keep the firmware checkout available at the same path when building the app.

## Use a local trezor-app-env checkout

Set `TREZOR_APP_ENV` to a complete local Git (`git+file:///...`) or GitHub (`github:owner/repo`) reference to select the trezor-app-env repository used by the generated app. Plain folder paths are not supported. For a local Git repository:

```sh
TREZOR_FIRMWARE=/absolute/path/to/trezor-firmware \
  TREZOR_APP_ENV=git+file:///absolute/path/to/trezor-app-env \
  nix develop git+file:///absolute/path/to/trezor-app-env --command app-create my-app
```

To select a tag, use `git+file:///absolute/path/to/trezor-app-env?ref=refs/tags/v0.1.0` or `github:cepetr/trezor-app-env/v0.1.0`. For an exact commit, use `?rev=<full-commit-hash>` with the local Git URL or append the full commit hash instead of the tag to the GitHub reference. Quote references containing query parameters and percent-encode spaces in paths.

`TREZOR_APP_ENV` selects the trezor-app-env input written to the generated app's `flake.nix`; it is not a runtime override for an already generated app. To run the generator from the same version, pass the same repository reference to `nix develop`. When the variable is unset, generated apps use `github:cepetr/trezor-app-env`.
