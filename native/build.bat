@echo off
rem Gereken: Visual Studio 2022 (C++), uv, D:\godot_cpp (git clone https://github.com/godotengine/godot-cpp)
rem Yeni bir motor sinifi kullanilirsa build_profile.json'a eklenir (yalniz onlar derlenir, kisa surer)
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul
cd /d "%~dp0"
set A=platform=windows custom_api_file=extension_api.json build_profile=build_profile.json -j11
uvx --from scons scons target=template_debug %A% > build_log.txt 2>&1
echo EXIT_DEBUG %ERRORLEVEL% >> build_log.txt
uvx --from scons scons target=template_release %A% >> build_log.txt 2>&1
echo EXIT_RELEASE %ERRORLEVEL% >> build_log.txt
