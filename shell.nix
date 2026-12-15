# Runtime + setup env for MFABD2 on NixOS (Avalonia + SkiaSharp + MaaFramework, agent venv)
{ pkgs ? import <nixpkgs> {} }:
let libs = with pkgs; [ icu fontconfig freetype libGL libx11 libice libsm libxcursor libxrandr libxi
                        libxext libxtst libxt libxkbfile libxinerama libxkbcommon wayland zlib
                        stdenv.cc.cc.lib dbus libei pipewire vulkan-loader ];
in pkgs.mkShell {
  packages = with pkgs; [ dotnet-runtime_10 python3 curl unzip ];
  LD_LIBRARY_PATH = pkgs.lib.makeLibraryPath libs;
  DOTNET_ROOT = "${pkgs.dotnet-runtime_10}/share/dotnet";
}
