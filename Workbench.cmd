@echo off
REM Opens Emerson Workbench. Double-click this, or pin it to the taskbar.
REM
REM No server, no port, nothing left running. Every page Home links to loads
REM over file:// -- the lab and LPE pages are self-contained single files, and
REM the courses read course-data.js. If a page ever grows a fetch() or an ES
REM module it needs a real origin: run "05 - Home\serve.js" then, and see that
REM file header for how to recognise the symptom.
REM
REM Handed to the shell through url.dll rather than `start`, on purpose:
REM `start` needs a console to do this and opens a stray command window when
REM there is not one. This form behaves the same either way.
REM
REM %~dp0 is this file directory and already ends in a backslash, so the vault
REM can be moved or cloned anywhere without editing this file.
set "WB_HOME=%~dp005 - Home\index.html"
if not exist "%WB_HOME%" (
  echo Cannot find "%WB_HOME%"
  echo Is this file still at the vault root?
  pause
  exit /b 1
)
rundll32.exe url.dll,FileProtocolHandler "%WB_HOME%"
