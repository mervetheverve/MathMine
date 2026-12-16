@echo off
setlocal
pushd "%~dp0"
python main.py
if errorlevel 1 pause
popd
endlocal
