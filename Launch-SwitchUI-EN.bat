@echo off
title Switch UI (EN) - AI Skills & MCP Profile Manager
switch-ui --edition en
if errorlevel 1 (
    echo.
    echo Failed to launch switch-ui. Press any key to exit...
    pause >nul
)
