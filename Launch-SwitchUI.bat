@echo off
title Agent Loadouts - AI Skills & MCP Paneli
agent-loadouts
if errorlevel 1 (
    python -m switch_ui
)
if errorlevel 1 (
    echo.
    echo agent-loadouts baslatilamadi. Pencereyi kapatmak icin bir tusa basin...
    pause >nul
)
