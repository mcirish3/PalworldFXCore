@echo off
rem Build xinput1_3.dll (Windows x64) with Zig. Install it with: pip install ziglang
cd /d "%~dp0"
if not exist dist mkdir dist
python -m ziglang cc -target x86_64-windows-gnu -O2 -shared -Wall -Wextra -o dist\xinput1_3.dll src\xinput_proxy.c src\fxcore.c src\audiodiag.c src\xinput1_3.def -ladvapi32 -s || exit /b 1
del /q dist\*.lib dist\*.pdb 2>nul
echo Built dist\xinput1_3.dll
