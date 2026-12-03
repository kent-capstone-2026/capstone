{
  description = "A basic flake with a shell";
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixpkgs-unstable";
  inputs.systems.url = "github:nix-systems/default";
  inputs.flake-utils = {
    url = "github:numtide/flake-utils";
    inputs.systems.follows = "systems";
  };

  outputs = {
    nixpkgs,
    flake-utils,
    ...
  }:
    flake-utils.lib.eachDefaultSystem (
      system: let
        pkgs = nixpkgs.legacyPackages.${system};
        # nixpkgs' mprocs only bundles an early dekit preview that ignores dekit.yaml.
        dekit = pkgs.stdenvNoCC.mkDerivation rec {
          pname = "dekit";
          version = "0.10.3";
          src = pkgs.fetchurl {
            url = "https://github.com/pvolok/dekit/releases/download/v${version}/dekit-x86_64-unknown-linux-musl.tar.gz";
            hash = "sha256-Esk1Rq9PNSWGEHhdVXUZyqWkeAVjv4RdS9C4AQx3QdU=";
          };
          sourceRoot = ".";
          installPhase = "install -Dm755 dekit $out/bin/dekit";
        };
      in {
        devShells.default = pkgs.mkShell {
          packages =
            [
              pkgs.bashInteractive
              pkgs.just
              pkgs.uv
              pkgs.python3
            ]
            ++ pkgs.lib.optional (system == "x86_64-linux") dekit;
          # uv's own Python downloads are generic Linux binaries that NixOS cannot start, so
          # uv is held to the Python from this shell.
          UV_PYTHON_PREFERENCE = "only-system";
          UV_PYTHON_DOWNLOADS = "never";
        };
      }
    );
}
