{
  description = "Development environment for a Trezor app";

  inputs = {
{%- if env_url %}
    trezor-app-env.url = "{{env_url}}";
{%- else %}
    trezor-app-env.url = "github:trezor/trezor-app-env";
{%- endif %}
    # Also used by `nix develop` for the interactive bash.
    nixpkgs.follows = "trezor-app-env/nixpkgs";
  };

  outputs = { trezor-app-env, ... }:
    trezor-app-env.inputs.flake-utils.lib.eachDefaultSystem (system: {
      devShells.default = trezor-app-env.devShells.${system}.app;
    });
}
