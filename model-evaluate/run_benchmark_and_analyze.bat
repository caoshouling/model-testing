@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

echo ========================================
echo 模型性能压测与分析一体化工具
echo ========================================
echo.
echo 此脚本将自动完成:
echo   1. 运行性能压测
echo   2. 解析测试结果
echo   3. 生成性能图表
echo   4. 生成分析报告
echo.
echo llmuses文档: https://evalscope.readthedocs.io/zh-cn/latest/user_guides/stress_test/quick_start.html
echo ========================================
echo.

:: 设置项目根目录
set PROJECT_ROOT=%~dp0
cd /d "%PROJECT_ROOT%"

:: 加载配置文件
if not exist "config\benchmark_config.bat" (
    echo ERROR: 配置文件未找到: config\benchmark_config.bat
    echo 请确保配置文件存在
    exit /b 1
)
call "config\benchmark_config.bat"

:: ============================================
:: 第一步: 环境检查
:: ============================================
echo [步骤 1/4] 检查环境...
echo.

:: 检查虚拟环境
if not exist "%VENV_PATH%\Scripts\activate.bat" (
    echo ERROR: 虚拟环境未找到: %VENV_PATH%
    exit /b 1
)

:: 激活虚拟环境
call "%VENV_PATH%\Scripts\activate.bat"
if %ERRORLEVEL% neq 0 (
    echo ERROR: 无法激活虚拟环境
    exit /b 1
)

:: 检查 Python
where python >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo ERROR: Python 未找到
    exit /b 1
)

:: 检查 llmuses
python -c "import llmuses" >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo ERROR: llmuses 未安装，请运行: pip install llmuses
    exit /b 1
)

:: 检查数据集
if not exist "%DATASET_DIR%" (
    echo ERROR: 数据集目录未找到: %DATASET_DIR%
    echo 请先运行: cd scripts\data_generation ^&^& python generate_test_data.py
    exit /b 1
)

echo ✓ 环境检查通过
echo.

:: ============================================
:: 第二步: 创建运行目录
:: ============================================
echo [步骤 2/4] 创建运行目录...
echo.

:: 生成带时间戳的运行目录（使用实际模型名称）
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set datetime=%%I
set RUN_DIR=results\evaluate-%MODEL_NAME%_%datetime:~0,8%_%datetime:~8,6%
set RUN_DIR_NAME=evaluate-%MODEL_NAME%_%datetime:~0,8%_%datetime:~8,6%

:: 创建目录结构
if not exist "%RUN_DIR%" mkdir "%RUN_DIR%"
if not exist "%RUN_DIR%\logs" mkdir "%RUN_DIR%\logs"
if not exist "%RUN_DIR%\databases" mkdir "%RUN_DIR%\databases"
if not exist "%RUN_DIR%\charts" mkdir "%RUN_DIR%\charts"
if not exist "%RUN_DIR%\plots" mkdir "%RUN_DIR%\plots"
if not exist "%RUN_DIR%\reports" mkdir "%RUN_DIR%\reports"

set LOG_FILE=%RUN_DIR%\logs\evaluate-%MODEL_NAME%_%datetime:~0,8%_%datetime:~8,6%.log

echo ✓ 运行目录已创建: %RUN_DIR%
echo ✓ 日志文件: %LOG_FILE%
echo.

:: 写入日志头
echo ======================================== >> "%LOG_FILE%"
echo 模型性能压测 >> "%LOG_FILE%"
echo ======================================== >> "%LOG_FILE%"
echo 运行目录: %RUN_DIR% >> "%LOG_FILE%"
echo 日志文件: %LOG_FILE% >> "%LOG_FILE%"
echo 开始时间: %date% %time% >> "%LOG_FILE%"
echo 数据集位置: %DATASET_DIR% >> "%LOG_FILE%"
echo ======================================== >> "%LOG_FILE%"
echo. >> "%LOG_FILE%"

:: ============================================
:: 第三步: 运行性能压测
:: ============================================
echo [步骤 3/4] 运行性能压测...
echo.

echo 测试配置:
echo   模型名称: %MODEL_NAME%
echo   API URL: %API_URL%
echo   Token 大小: %TOKENS%
echo   并发数: %PARALLELS%
echo   每组请求数: 并发数 x %NUMBER_MULTIPLIER%
echo   测试间隔: %TEST_INTERVAL% 秒
echo   手动确认: %MANUAL_CONFIRM%
echo.

:: 运行压测
for %%t in (%TOKENS%) do (
    if not exist "%DATASET_DIR%\%%t_tokens.jsonl" (
        echo ERROR: 数据集文件未找到: %DATASET_DIR%\%%t_tokens.jsonl >> "%LOG_FILE%"
        echo ERROR: 数据集文件未找到: %DATASET_DIR%\%%t_tokens.jsonl
        exit /b 1
    )
    
    for %%p in (%PARALLELS%) do (
        echo. >> "%LOG_FILE%"
        echo [%date% %time%] 测试: tokens=%%t, parallel=%%p >> "%LOG_FILE%"
        echo [%date% %time%] 测试: tokens=%%t, parallel=%%p
        
        :: 计算请求数
        set /a NUMBER=%%p * !NUMBER_MULTIPLIER!
        
        :: 运行压测（使用配置文件中的参数）
        llmuses perf ^
            --url "%API_URL%" ^
            --parallel %%p ^
            --stream ^
            --model "%MODEL_NAME%" ^
            --dataset-path "%DATASET_DIR%\%%t_tokens.jsonl" ^
            --number !NUMBER! ^
            --max-prompt-length %MAX_PROMPT_LENGTH% ^
            --api %API_TYPE% ^
            --read-timeout %READ_TIMEOUT% ^
            --connect-timeout %CONNECT_TIMEOUT% ^
            --log-every-n-query %LOG_EVERY_N_QUERY% >> "%LOG_FILE%" 2>&1
        
        if !ERRORLEVEL! neq 0 (
            echo [%date% %time%] 警告: 测试失败 tokens=%%t, parallel=%%p >> "%LOG_FILE%"
            echo [%date% %time%] 警告: 测试失败 tokens=%%t, parallel=%%p
        ) else (
            echo [%date% %time%] 测试完成 tokens=%%t, parallel=%%p >> "%LOG_FILE%"
            echo [%date% %time%] 测试完成 tokens=%%t, parallel=%%p
        )
        
        :: 移动并重命名数据库文件到运行目录（使用实际模型名称）
        :: 使用 call 来确保变量正确展开
        call :move_database %%t %%p
        
        :: 测试间隔和手动确认
        if "%MANUAL_CONFIRM%"=="yes" (
            echo.
            echo ----------------------------------------
            echo 测试完成: tokens=%%t, parallel=%%p
            echo 按任意键继续下一个测试，或 Ctrl+C 取消...
            echo ----------------------------------------
            pause >nul
        ) else (
            :: 自动等待指定秒数
            echo.
            echo 等待 %TEST_INTERVAL% 秒后继续下一个测试...
            timeout /t %TEST_INTERVAL% /nobreak >nul
        )
    )
)

echo. >> "%LOG_FILE%"
echo ======================================== >> "%LOG_FILE%"
echo 压测结束时间: %date% %time% >> "%LOG_FILE%"
echo ======================================== >> "%LOG_FILE%"

echo.
echo ✓ 性能压测完成
echo.

:: ============================================
:: 第四步: 分析结果并生成图表
:: ============================================
echo [步骤 4/4] 分析结果并生成图表...
echo.

:: 检查必要的 Python 包
echo 检查分析所需的 Python 包...
python -c "import matplotlib, seaborn, pandas, numpy" >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo 警告: 缺少必要的 Python 包
    echo 正在安装: matplotlib seaborn pandas numpy
    pip install matplotlib seaborn pandas numpy -q
    if %ERRORLEVEL% neq 0 (
        echo 错误: 无法安装必要的包
        echo 请手动安装: pip install matplotlib seaborn pandas numpy
        goto :skip_analysis
    )
)
echo ✓ Python 包检查通过
echo.

:: 运行分析脚本（指定运行目录名称，不含 results\ 前缀）
echo 运行分析脚本...
echo 分析目录: %RUN_DIR%
python scripts\analysis\analyze_and_plot.py "%RUN_DIR_NAME%"
if %ERRORLEVEL% neq 0 (
    echo.
    echo 警告: 分析脚本执行失败
    echo 可能原因:
    echo   1. Python 包未正确安装
    echo   2. 日志文件格式不正确
    echo   3. 日志中没有完整的测试数据
    echo.
    echo 请手动运行以查看详细错误:
    echo   python scripts\analysis\analyze_and_plot.py "%RUN_DIR_NAME%"
    echo   python scripts\analysis\analyze_and_plot.py
    echo.
    goto :skip_analysis
) else (
    echo ✓ 分析完成
)

:skip_analysis
echo.

:: ============================================
:: 完成总结
:: ============================================
echo ========================================
echo 全部完成！
echo ========================================
echo.
echo 结果位置: %RUN_DIR%\
echo.
echo 目录结构:
echo   %RUN_DIR%\
echo   ├── logs\           - 压测日志
echo   ├── databases\      - 数据库文件
echo   ├── plots\          - 性能图表
echo   └── reports\        - 分析报告
echo.
echo 生成的文件:
echo   1. %LOG_FILE%
echo   2. %RUN_DIR%\reports\benchmark_summary.csv
echo   3. %RUN_DIR%\plots\首Token延迟热力图.png
echo   4. %RUN_DIR%\plots\吞吐量折线图.png
echo   5. %RUN_DIR%\plots\首Token延迟折线图.png
echo   6. %RUN_DIR%\plots\吞吐量热力图.png
echo   7. %RUN_DIR%\plots\每秒tokens数折线图.png
echo   8. %RUN_DIR%\plots\综合性能对比.png
echo.
echo 说明:
echo   - 吞吐量: 系统总的输出tokens/秒
echo   - 每秒tokens数: 单个并发的输出tokens/秒 (吞吐量/并发数)
echo.
echo 查看结果:
echo   - 打开 %RUN_DIR%\plots\ 查看图表
echo   - 打开 %RUN_DIR%\reports\benchmark_summary.csv 查看数据
echo.

:: 退出虚拟环境
deactivate

pause

goto :eof

:: ============================================
:: 子程序: 移动数据库文件
:: ============================================
:move_database
setlocal
set TOKEN_SIZE=%1
set PARALLEL_NUM=%2

for %%f in (%MODEL_NAME%_benchmark_*.db) do (
    if exist "%%f" (
        :: 获取原文件名（不含扩展名）
        set DBFILE=%%~nf
        
        :: 使用字符串替换提取时间戳部分
        set TIMESTAMP=!DBFILE:%MODEL_NAME%_benchmark_=!
        
        :: 构建新文件名
        set NEWNAME=%MODEL_NAME%_tokens%TOKEN_SIZE%_parallel%PARALLEL_NUM%_!TIMESTAMP!.db
        
        :: 移动并重命名
        move "%%f" "%RUN_DIR%\databases\!NEWNAME!" >nul 2>&1
        if !ERRORLEVEL! equ 0 (
            echo [%date% %time%] 数据库文件已移动: %%f -^> !NEWNAME! >> "%LOG_FILE%"
        ) else (
            echo [%date% %time%] 警告: 无法移动数据库文件: %%f >> "%LOG_FILE%"
        )
    )
)
endlocal
goto :eof
