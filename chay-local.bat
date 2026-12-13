@echo off
cd /d "%~dp0"
title Duong Den Vinh Quang 11A1
py -3 -u "%~dp0chay_local.py"
if errorlevel 1 pause
