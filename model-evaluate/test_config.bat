@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

echo 测试配置文件加载...
echo.

:: 加载配置文件
if not exist "config\benchmark_config.bat" (
    echo ERROR: 配置文件未找到
    exit /b 1
)

call "config\benchmark_config.bat"

echo 配置加载完成，显示变量值:
echo.
echo TOKENS = [%TOKENS%]
echo PARALLELS = [%PARALLELS%]
echo MODEL_NAME = [%MODEL_NAME%]
echo.

echo 测试 TOKENS 循环:
for %%t in (%TOKENS%) do (
    echo   - Token: %%t
)

echo.
echo 测试 PARALLELS 循环:
for %%p in (%PARALLELS%) do (
    echo   - Parallel: %%p
)

echo.
echo 测试嵌套循环:
for %%t in (%TOKENS%) do (
    for %%p in (%PARALLELS%) do (
        echo   - tokens=%%t, parallel=%%p
    )
)

pause
