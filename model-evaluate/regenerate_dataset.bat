@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

echo ========================================
echo 重新生成测试数据集
echo ========================================
echo.

:: 设置虚拟环境路径
set VENV_PATH=D:\workspace\python\python-test\.venv1

:: 激活虚拟环境
if exist "%VENV_PATH%\Scripts\activate.bat" (
    call "%VENV_PATH%\Scripts\activate.bat"
)

:: 切换到数据生成目录
cd scripts\data_generation

echo 正在生成数据集...
echo 配置:
echo   - 模式: token-based
echo   - 样本数: 380
echo   - Token 大小: 512, 1024, 2048, 4096,6144,8192,10240
echo.

python generate_test_data.py --mode token --num-samples 380 --sizes 128,512,1024,2048,4096,6144,8192,10240

if %ERRORLEVEL% neq 0 (
    echo.
    echo 错误: 数据生成失败
    cd ..\..
    pause
    exit /b 1
)

echo.
echo ========================================
echo 数据集生成完成！
echo ========================================
echo.
echo 位置: datasets\generated\token_based\
echo.
dir ..\..\datasets\generated\token_based\*.jsonl

cd ..\..

:: 验证数据集编码
echo.
echo 验证数据集编码...
python -c "import json; f = open('datasets/generated/token_based/512_tokens.jsonl', 'r', encoding='utf-8'); data = json.loads(f.readline()); print('✓ 编码正确'); print('示例 prompt 前100字符:', data['prompt'][:100]); f.close()"

if %ERRORLEVEL% neq 0 (
    echo 警告: 数据集编码可能有问题
)

echo.
deactivate
pause
