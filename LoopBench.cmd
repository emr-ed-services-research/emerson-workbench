@echo off
REM Starts the LoopBench faceplate and opens it.
REM
REM   LoopBench.cmd             finds the bench and attaches to it. If nothing
REM                             answers, falls back to the cascade demo -- a flow
REM                             loop inside a temperature loop, with a supply sag.
REM   LoopBench.cmd cascade     the demo, even with the bench plugged in
REM   LoopBench.cmd single      one temperature loop, no inner loop
REM   LoopBench.cmd positioner  a valve and nothing else, as the real bench is
REM   LoopBench.cmd COM4        real hardware on that port
REM
REM LoopBench is a sibling project, not part of this vault -- Workbench is the
REM front door to it, not its home. Standard library only, nothing to install.
title LoopBench
set "LB=%~dp0..\LoopBench"
if not exist "%LB%\src\loopbench\web\__main__.py" (
  echo.
  echo   LoopBench is not beside the vault.
  echo   Looked in: %LB%
  echo.
  pause
  exit /b 1
)
cd /d "%LB%"
set "PYTHONPATH=%LB%\src"
set "MODE=%~1"
REM  No argument means NO --sim: the faceplate then looks for the modem and
REM  asks whether anything is answering, so a connected bench is simply found.
REM  Passing --sim cascade here forced the simulator and made that impossible.
if "%MODE%"==""           set "ARGS="                 & goto :go
if /i "%MODE%"=="cascade"  set "ARGS=--sim cascade"     & goto :go
if /i "%MODE%"=="single"   set "ARGS=--sim temperature" & goto :go
if /i "%MODE%"=="positioner" set "ARGS=--sim positioner" & goto :go
set "ARGS=--port-name %MODE%"
:go
start "" "http://127.0.0.1:8787/"
python -m loopbench.web %ARGS%
if errorlevel 1 pause
