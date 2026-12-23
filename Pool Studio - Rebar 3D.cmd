@echo off
setlocal
set "ELECTRON_RUN_AS_NODE="
set "OPENCALQUE_BACKGROUND="
set "ELECTRON_RENDERER_URL="
set "studio=%~dp0opencalque\apps\desktop"
start "" "%studio%\node_modules\electron\dist\electron.exe" "%studio%" "%~dp0Rebar-3D-Demo.opencalque"
