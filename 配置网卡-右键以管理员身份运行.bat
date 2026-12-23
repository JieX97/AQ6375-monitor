@echo off
rem Right-click this file and choose "Run as administrator" (needs admin to change NIC IP).
rem It runs setup_pc_network.ps1: sets the wired NIC to 192.168.1.20/24 with gateway 192.168.1.1, then pings 192.168.1.9.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup_pc_network.ps1"
echo.
echo ---------- log ----------
type "%~dp0setup_pc_network.log"
echo -------------------------
pause
