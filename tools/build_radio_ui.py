#!/usr/bin/env python3
"""Build actual RadioFoundry host UI as a browser module using emcc."""
import pathlib,sys,shutil,subprocess
root=pathlib.Path(sys.argv[1]).resolve()
out=pathlib.Path(sys.argv[2]).resolve()
out.mkdir(parents=True,exist_ok=True)
here=pathlib.Path(__file__).resolve().parents[1]
subprocess.run([sys.executable,str(here/"tools/prepare_vk_ui.py"),str(root)],check=True)
subprocess.run([sys.executable,str(here/"tools/prepare_host_mapped_ui.py"),str(root)],check=True)
host=root/"tests/host"
shutil.copy2(here/"simulator/wasm_bridge.c",host/"vk_browser.c")
# Reuse upstream source lists, generated translation and About headers.
mk=host/"vk-browser.mk"
mk.write_text("""include Makefile
vk-browser: vk_browser.c $(UIDEPS) $(CJK)
\t emcc $(UIFLAGS) -DCONFIG_SATELLITE_TLE=1 -DCONFIG_P25=1 -DCONFIG_P25_TRUNK=1 -DCONFIG_NXDN=1 -O1 vk_browser.c $(UIAPP) $(CJK) -sUSE_ZLIB=1 -sMODULARIZE=1 -sEXPORT_ES6=1 -sENVIRONMENT=web -sALLOW_MEMORY_GROWTH=1 -sNO_EXIT_RUNTIME=1 -sEXPORTED_FUNCTIONS='["_vk_reset","_vk_key","_vk_error","_vk_frame"]' -sEXPORTED_RUNTIME_METHODS='["ccall","UTF8ToString"]' -o $(VK_OUT)/radio-ui.mjs
""")
subprocess.run(["make","-f",str(mk),"vk-browser","VK_OUT="+str(out)],cwd=host,check=True)
for n in ("radio-ui.mjs","radio-ui.wasm"):
 p=out/n
 if not p.is_file() or not 0<p.stat().st_size<25*1024*1024:raise RuntimeError("Missing/oversized browser engine: "+n)
shutil.copy2(root/"LICENSE",out/"LICENSE.txt")
