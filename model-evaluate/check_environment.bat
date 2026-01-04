@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

echo ========================================
echo 环境检查工具
echo ========================================
echo.

:: 设置虚拟环境路径
set VENV_PATH=D:\workspace\python\python-test\.venv1

echo [1/6] 检查虚拟环境...
if not exist "%VENV_PATH%\Scripts\activate.bat" (
    echo ✗ 虚拟环境未找到: %VENV_PATH%
    goto :end
) else (
    echo ✓ 虚拟环境存在: %VENV_PATH%
)
echo.

echo [2/6] 激活虚拟环境...
call "%VENV_PATH%\Scripts\activate.bat"
if %ERRORLEVEL% neq 0 (
    echo ✗ 无法激活虚拟环境
    goto :end
) else (
    echo ✓ 虚拟环境已激活
)
echo.

echo [3/6] 检查 Python...
where python
python --version
if %ERRORLEVEL% neq 0 (
    echo ✗ Python 未找到
    goto :end
) else (
    echo ✓ Python 可用
)
echo.

echo [4/6] 检查 llmuses...
python -c "import llmuses; print('llmuses 版本:', llmuses.__version__ if hasattr(llmuses, '__version__') else '未知')"
if %ERRORLEVEL% neq 0 (
    echo ✗ llmuses 未安装
    echo 安装命令: pip install llmuses
    goto :end
) else (
    echo ✓ llmuses 已安装
)
echo.

echo [5/6] 检查分析所需的包...
python -c "import matplotlib; print('matplotlib:', matplotlib.__version__)"
if %ERRORLEVEL% neq 0 (
    echo ✗ matplotlib 未安装
    set MISSING_PACKAGES=1
) else (
    echo ✓ matplotlib 已安装
)

python -c "import seaborn; print('seaborn:', seaborn.__version__)"
if %ERRORLEVEL% neq 0 (
    echo ✗ seaborn 未安装
    set MISSING_PACKAGES=1
) else (
    echo ✓ seaborn 已安装
)

python -c "import pandas; print('pandas:', pandas.__version__)"
if %ERRORLEVEL% neq 0 (
    echo ✗ pandas 未安装
    set MISSING_PACKAGES=1
) else (
    echo ✓ pandas 已安装
)

python -c "import numpy; print('numpy:', numpy.__version__)"
if %ERRORLEVEL% neq 0 (
    echo ✗ numpy 未安装
    set MISSING_PACKAGES=1
) else (
    echo ✓ numpy 已安装
)

if defined MISSING_PACKAGES (
    echo.
    echo 安装缺失的包:
    echo   pip install matplotlib seaborn pandas numpy
)
echo.

echo [6/6] 检查数据集...
if not exist "datasets\generated\token_based" (
    echo ✗ 数据集目录未找到: datasets\generated\token_based
    echo 生成数据集: cd scripts\data_generation ^&^& python generate_test_data.py
) else (
    echo ✓ 数据集目录存在
    dir /b datasets\generated\token_based\*.jsonl 2>nul
    if %ERRORLEVEL% neq 0 (
        echo ✗ 数据集文件未找到
        echo 生成数据集: cd scripts\data_generation ^&^& python generate_test_data.py
    ) else (
        echo ✓ 数据集文件存在
    )
)
echo.

:end
echo ========================================
echo 检查完成
echo ========================================
deactivate
pause
