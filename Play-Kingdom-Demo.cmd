@echo off
setlocal
pushd "%~dp0"
python main.py --kingdom-demo
if errorlevel 1 pause
popd
endlocal
