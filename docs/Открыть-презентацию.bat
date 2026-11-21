@echo off
chcp 65001 >nul
set "FILE=%~dp0JamikiFund_defense.pptx"
if not exist "%FILE%" set "FILE=%~dp0JamikiFund_защита_диплома.pptx"
if exist "%ProgramFiles%\Microsoft Office\root\Office16\POWERPNT.EXE" (
  start "" "%ProgramFiles%\Microsoft Office\root\Office16\POWERPNT.EXE" "%FILE%"
  exit /b 0
)
if exist "%ProgramFiles(x86)%\Microsoft Office\root\Office16\POWERPNT.EXE" (
  start "" "%ProgramFiles(x86)%\Microsoft Office\root\Office16\POWERPNT.EXE" "%FILE%"
  exit /b 0
)
start "" "%FILE%"
