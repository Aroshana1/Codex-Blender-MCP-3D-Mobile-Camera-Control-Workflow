@echo off
setlocal
if "%~1"=="" (
  echo Usage: Open_Phone_Camera.cmd path\to\your_project.blend
  echo Save your Blender project beside the phone_camera folder.
  pause
  exit /b 1
)
set "PROJECT_FILE=%~f1"
if not exist "%PROJECT_FILE%" (
  echo Blender project not found: %PROJECT_FILE%
  pause
  exit /b 1
)
set "BLENDER_EXE=C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
if not exist "%BLENDER_EXE%" (
  set "BLENDER_EXE="
  for /f "delims=" %%B in ('where.exe blender.exe 2^>nul') do if not defined BLENDER_EXE set "BLENDER_EXE=%%B"
)
if not defined BLENDER_EXE (
  echo Blender was not found. Edit this file with the path to blender.exe.
  pause
  exit /b 1
)
start "Phone Camera Controller" "%BLENDER_EXE%" "%PROJECT_FILE%" --python "%~dp0phone_camera\launch_controller.py"
