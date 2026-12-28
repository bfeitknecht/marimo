{
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { nixpkgs, ... }:
    {
      devShells = nixpkgs.lib.genAttrs [ "x86_64-linux" "aarch64-darwin" ] (
        system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
        in
        {
          default = pkgs.mkShell {
            packages = with pkgs; [
              coreutils
              just
              kubectl
              nixfmt
              prettier
              python313
              ruff
              shellcheck
              static-web-server
              taplo
              treefmt
              uv
            ];
          };
        }
      );
    };
}
