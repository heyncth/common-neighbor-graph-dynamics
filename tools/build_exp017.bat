@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars64.bat" || exit /b 1
cd /d "D:\Users\Admin\Desktop\ncthRs\math-discovery"
cl /nologo /O2 /EHsc /std:c++17 /permissive- /MD /I vendor\bliss-0.77\src experiments\exp017_geng_dyn.cpp /Fe:experiments\exp017_geng_dyn.exe vendor\bliss-0.77\build-msvc\bliss_static.lib /link /SUBSYSTEM:CONSOLE
exit /b %ERRORLEVEL%
