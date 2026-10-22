@echo off
rem Abre Raya sin consola negra detras.
pushd "%~dp0app"
start "" pythonw raya_app.py
popd
