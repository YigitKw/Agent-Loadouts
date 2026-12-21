@echo off
title Switch UI - Antigravity Skills & MCP Paneli
switch-ui
if errorlevel 1 (
    echo.
    echo switch-ui baslatilamadi. Pencereyi kapatmak icin bir tusa basin...
    pause >nul
)
