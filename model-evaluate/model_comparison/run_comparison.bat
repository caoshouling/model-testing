@echo off
chcp 65001 >nul
echo ========================================
echo 模型性能对比分析工具
echo ========================================
echo.

cd /d "%~dp0.."

echo 检查 Python 环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到 Python，请先安装 Python
    pause
    exit /b 1
)

echo.
echo 检查依赖包...
python -c "import pandas, matplotlib, seaborn" >nul 2>&1
if errorlevel 1 (
    echo 安装依赖包...
    pip install pandas matplotlib seaborn
)

echo.
echo 开始运行对比分析...
echo.
python model_comparison\compare_models.py

echo.
echo ========================================
echo 分析完成!
echo ========================================
pause
