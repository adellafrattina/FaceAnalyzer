@echo off

start "AUTH" cmd /k "cd /d %~dp0auth && start.bat"
start "MAIN" cmd /k "cd /d %~dp0main && start.bat"
start "WORKER" cmd /k "cd /d %~dp0worker && start.bat"

