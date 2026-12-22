#!/bin/bash
# Monta o motor Web enxuto do Godot 4.7.2: só o que o jogo usa (2D, sem física, sem
# 3D, sem navegação...). Cai de 38 MB para 17 MB, e o jogo abre bem mais rápido.
# Uma vez só: git clone --depth 1 -b 4.7.2-stable https://github.com/godotengine/godot
#             git clone --depth 1 https://github.com/emscripten-core/emsdk && emsdk install 4.0.11 && emsdk activate 4.0.11
#             pip install scons
# Uso: EMSDK=pasta/do/emsdk FONTE=pasta/do/godot ./montar.sh   (uns 15 minutos)
# O resultado (bin/godot.web.template_release.wasm32.nothreads.zip) vem para cá como
# web_nothreads_release.zip, e o export_presets.cfg já aponta para ele.
source "$EMSDK/emsdk_env.sh" >/dev/null 2>&1
cd "$FONTE"
nice -n 10 scons platform=web target=template_release threads=no production=yes optimize=size_extra lto=${LTO:-full} -j${J:-3} \
  disable_3d=yes disable_advanced_gui=yes disable_physics_2d=yes disable_physics_3d=yes disable_navigation_2d=yes disable_navigation_3d=yes disable_xr=yes \
  deprecated=yes minizip=no brotli=no vulkan=no \
  modules_enabled_by_default=no module_gdscript_enabled=yes module_freetype_enabled=yes module_text_server_adv_enabled=yes module_webp_enabled=yes \
  module_regex_enabled=yes module_vorbis_enabled=yes module_ogg_enabled=yes module_websocket_enabled=yes graphite=no \
  progress=no
echo "FIM $?"
