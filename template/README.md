# Trezor App

This is a minimal Trezor app created from a template. It serves a fictional
coin with two requests, so every piece a real app needs is present once and
nothing else is:

| Request | What the app does | Response |
|---|---|---|
| `{{ project-name | pascal_case }}GetAddress` | Derives the key at `address_n`, computes its address MAC, and shows the address when `show_display` is set | `{{ project-name | pascal_case }}Address` |
| `{{ project-name | pascal_case }}SignMessage` | Shows the message, waits for a hold to confirm, and signs its SHA-256 digest with the key at `address_n` | `{{ project-name | pascal_case }}MessageSignature` |

An "address" is the compressed public key, hex encoded; a real coin hashes and
encodes the key its own way in `src/common.rs`. The manifest allows secp256k1
on the testnet BIP-44 paths (`m/44'/1'/account'/change/address_index/**`), so
every other path is refused by Core with "Forbidden key path".

## Layout

- `Cargo.toml` — the crate, and in `[package.metadata.trezor]` the app manifest
  Core reads: id, name, memory, allowed curves and paths.
- `build.rs` — compiles the protobufs and the translations, and sets the app up
  for linking (`trezor-app-build`).
- `protob/` — `messages.proto` numbers the app's messages, `app.proto` defines
  them, `common.proto` holds the `Failure` the app answers errors with.
- `src/lib.rs` — the wire dispatch: one `wire_handler!` per request.
- `src/get_address.rs`, `src/sign_message.rs` — one handler per request.
- `src/common.rs` — the coin's constants and address derivation.
- `src/paths.rs` — BIP-32 path formatting and the account name for the UI.
- `translations/` — one JSON per language; `tr!("key")` reads it at compile time.
  Every key the app uses must be present in every language, or the build fails.
- `tests/` — pytest device tests. `conftest.py`, `extapp_session.py`, `ui_tests/`
  and `show_results.py` are the test scaffolding shared by all apps; `app.py`
  is the host side of the app's requests, and `test_*.py` use it.
  `tests/generated/messages.py` is generated from `protob/` by `app-tool`.

## Making it your own

1. Set the manifest in `Cargo.toml`: the allowed `curves` and `paths`, and the
   memory sizes.
2. Replace the two requests with the app's own, in `protob/`, `src/` and `tests/`.
3. Record the UI fixtures (below) once the screens are final.

## Build and test

When using a local firmware checkout, keep it available at the path used when
generating the app.

Enter the development environment:

```sh
nix develop
```

Build the app for hardware:

```sh
app-tool build
```

Or build it for the emulator:

```sh
app-tool build -e
```

Run the host unit tests (the `#[cfg(test)]` modules) and the embedded lint:

```sh
app-tool test --lang en
app-tool clippy --lang en
```

The device tests need a running emulator with app loading and debuglink:

```sh
app-tool device-test -m t3w1 -e   # builds, loads, tests
```

Add `--ui test` to compare the screens against `tests/ui_tests/fixtures.json`,
`--ui record` to record them; `./tests/show_results.py` opens the report of the
last run.

## Upgrade the SDK

To upgrade the SDK, exit the current shell and enter the desired tagged
environment from the app directory:

```sh
nix develop github:trezor/trezor-app-env/<tag>
upgrade-sdk
```

This pins the environment revision, removes local firmware overrides, updates
`Cargo.lock`. Review the changes, unset `TREZOR_FIRMWARE` if set, and re-enter
`nix develop`. Run `app-tool build` to check for migration errors.