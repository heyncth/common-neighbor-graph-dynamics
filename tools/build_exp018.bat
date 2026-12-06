@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars64.bat" || exit /b 1
cd /d "D:\Users\Admin\Desktop\ncthRs\math-discovery"
cl /nologo /O2 /EHsc /std:c++17 /permissive- /MD /Fe:experiments\exp018_phase2.exe experiments\exp018_phase2.cpp /link /SUBSYSTEM:CONSOLE || exit /b 1
echo BUILD_OK
