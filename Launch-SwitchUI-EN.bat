@echo off
title Agent Loadouts (EN) - AI Skills & MCP Profile Manager
agent-loadouts --edition en
if errorlevel 1 (
    python -m switch_ui --edition en
)
if errorlevel 1 (
    echo.
    echo Failed to launch agent-loadouts. Press any key to exit...
    pause >nul
)
