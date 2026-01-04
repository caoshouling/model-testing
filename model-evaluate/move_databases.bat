@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

echo ========================================
echo 数据库文件整理工具
echo ========================================
echo.
echo 此脚本将移动根目录下的数据库文件到对应的运行目录
echo.

:: 查找所有数据库文件
set DB_COUNT=0
for %%f in (qwen3-30b-a3b-awq_benchmark_*.db) do (
    set /a DB_COUNT+=1
)

if %DB_COUNT%==0 (
    echo 未找到需要移动的数据库文件
    goto :end
)

echo 找到 %DB_COUNT% 个数据库文件
echo.

:: 处理每个数据库文件
for %%f in (qwen3-30b-a3b-awq_benchmark_*.db) do (
    echo 处理: %%f
    
    :: 从文件名提取日期时间 (格式: qwen3-30b-a3b-awq_benchmark_YYYY_MM_DD_HH_MM_SS_XXXXXX.db)
    set FILENAME=%%~nf
    set DATETIME=!FILENAME:~30,15!
    
    :: 转换为目录格式 (YYYYMMDD_HHMMSS)
    set DIR_DATE=!DATETIME:_=!
    set DIR_DATE=!DIR_DATE:~0,8!_!DIR_DATE:~9,6!
    
    :: 查找匹配的运行目录
    set TARGET_DIR=
    for /d %%d in (results\evaluate-Qwen3-14B_m_*) do (
        set DIRNAME=%%~nd
        set RUN_DATE=!DIRNAME:~24!
        
        :: 检查日期是否匹配（允许几分钟的误差）
        if "!RUN_DATE:~0,8!"=="!DIR_DATE:~0,8!" (
            set TARGET_DIR=%%d\databases
        )
    )
    
    if defined TARGET_DIR (
        if exist "!TARGET_DIR!" (
            move "%%f" "!TARGET_DIR!\" >nul 2>&1
            if !ERRORLEVEL!==0 (
                echo   ✓ 已移动到: !TARGET_DIR!\
            ) else (
                echo   ✗ 移动失败
            )
        ) else (
            echo   ✗ 目标目录不存在: !TARGET_DIR!
        )
    ) else (
        echo   ? 未找到匹配的运行目录，跳过
    )
    echo.
)

:end
echo ========================================
echo 完成
echo ========================================
pause
