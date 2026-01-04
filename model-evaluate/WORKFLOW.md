# 工作流程指南

## 📋 完整流程

```
┌─────────────────────────────────────────────────────────────┐
│                     首次使用流程                              │
└─────────────────────────────────────────────────────────────┘

1️⃣ 环境检查
   ↓
   check_environment.bat
   ↓
   ✓ 检查虚拟环境、Python、依赖包、数据集

2️⃣ 生成数据集（如果不存在）
   ↓
   regenerate_dataset.bat
   ↓
   ✓ 生成 380 条样本 × 4 种 token 大小

3️⃣ 验证数据集（可选但推荐）
   ↓
   python scripts\tools\diagnose_dataset.py
   ↓
   ✓ 检查编码、格式、内容

4️⃣ 运行压测与分析
   ↓
   run_benchmark_and_analyze.bat
   ↓
   ✓ 自动压测 → 自动分析 → 生成图表

5️⃣ 查看结果
   ↓
   results\最新目录\
   ├── plots\          ← 查看图表
   └── reports\        ← 查看数据
```

## 🚀 快速开始（3 步）

如果环境已配置好：

```bash
# 1. 生成数据集
regenerate_dataset.bat

# 2. 运行压测
run_benchmark_and_analyze.bat

# 3. 查看结果
# 打开 results\最新目录\plots\
```

## 🔧 日常使用流程

```
┌─────────────────────────────────────────────────────────────┐
│                     日常压测流程                              │
└─────────────────────────────────────────────────────────────┘

修改配置（可选）
   ↓
   编辑 config\benchmark_config.bat
   - 调整 TOKENS
   - 调整 PARALLELS
   - 调整 MODEL_NAME
   - 调整 API_URL
   - 调整 TEST_INTERVAL
   ↓
运行压测
   ↓
   run_benchmark_and_analyze.bat
   ↓
   等待完成（自动生成图表）
   ↓
查看结果
   ↓
   results\evaluate-Qwen3-14B_m_YYYYMMDD_HHMMSS\
   ├── plots\首Token延迟热力图.png
   ├── plots\吞吐量折线图.png
   ├── plots\每秒tokens数折线图.png
   └── reports\benchmark_summary.csv
   ↓
重新分析（可选）
   ↓
   # 分析最新目录
   python scripts\analysis\analyze_and_plot.py
   
   # 或分析指定目录
   python scripts\analysis\analyze_and_plot.py evaluate-Qwen3-14B_m_20251221_180214
```

## 🔍 问题排查流程

```
┌─────────────────────────────────────────────────────────────┐
│                     问题排查流程                              │
└─────────────────────────────────────────────────────────────┘

遇到问题
   ↓
   ┌─────────────────────────────────────┐
   │ 问题类型？                           │
   └─────────────────────────────────────┘
        ↓           ↓           ↓
    环境问题    数据集问题   压测问题
        ↓           ↓           ↓
   check_     diagnose_    查看日志
   environment  dataset    results\...\logs\
        ↓           ↓           ↓
   安装缺失   重新生成    调整参数
   的包      数据集      或配置
```

## 📊 结果分析流程

```
┌─────────────────────────────────────────────────────────────┐
│                     结果分析流程                              │
└─────────────────────────────────────────────────────────────┘

压测完成
   ↓
查看图表
   ↓
   plots\首Token延迟热力图.png
   ↓
   识别高延迟区域
   ↓
   plots\吞吐量折线图.png
   ↓
   找到最佳并发数
   ↓
   plots\每秒tokens数折线图.png
   ↓
   评估扩展性
   ↓
查看数据
   ↓
   reports\benchmark_summary.csv
   ↓
   导入 Excel 或 Python 深入分析
   ↓
生成报告
   ↓
   总结性能指标和优化建议
```

## 🛠️ 工具使用场景

### check_environment.bat
**使用场景**：
- ✅ 首次使用
- ✅ 更换环境
- ✅ 遇到环境相关错误
- ✅ 安装新的依赖包后

**输出**：
- 虚拟环境状态
- Python 版本
- 依赖包版本
- 数据集状态

### regenerate_dataset.bat
**使用场景**：
- ✅ 首次使用
- ✅ 数据集损坏或乱码
- ✅ 需要不同的样本数
- ✅ 需要不同的 token 大小

**配置**：
```bash
# 修改样本数
--num-samples 380

# 修改 token 大小
--sizes 512,1024,2048,4096
```

### diagnose_dataset.py
**使用场景**：
- ✅ 生成数据集后验证
- ✅ 遇到中文乱码
- ✅ 压测失败，怀疑数据集问题
- ✅ 从其他地方复制数据集后

**输出**：
- 文件大小和行数
- 编码检查结果
- 中文字符统计
- 乱码检测结果

### run_benchmark_and_analyze.bat
**使用场景**：
- ✅ 日常压测（推荐）
- ✅ 需要完整的结果和图表
- ✅ 无人值守运行

**特点**：
- 自动压测
- 自动分析
- 自动生成图表
- 测试间隔机制

### move_databases.bat
**使用场景**：
- ✅ 整理旧的数据库文件
- ✅ 数据库文件在错误位置

**功能**：
- 查找根目录下的 .db 文件
- 根据时间戳匹配运行目录
- 批量移动到正确位置

## 📝 配置文件说明

### 统一配置文件：config\benchmark_config.bat

**所有测试参数现在集中在一个配置文件中管理**，无需修改主脚本。

#### 测试参数配置

```batch
:: Token 大小配置（多个值用空格分隔）
set TOKENS=128 512 1024 2048 4096

:: 并发数配置（多个值用空格分隔）
set PARALLELS=1 5 10 15

:: 请求数倍数（每组请求数 = 并发数 × 倍数）
set NUMBER_MULTIPLIER=10

:: 测试间隔（秒）
set TEST_INTERVAL=10

:: 手动确认模式（yes/no）
set MANUAL_CONFIRM=no
```

#### 模型服务配置

```batch
:: API 端点 URL
:: qwen3-30b-a3b-awq: http://10.193.103.19:10001/model-service/v1/chat/completions
:: qwen3-14b:         http://10.193.103.19:10001/model-service/v1/chat/completions
:: deepseek_R1:       http://10.193.103.19:10001/model-service-sc-ds/v1/chat/completions
set API_URL=http://10.193.103.19:10001/model-service-sc-ds/v1/chat/completions

:: 模型名称（会自动用于目录和文件命名）
set MODEL_NAME=deepseek_R1

:: API 类型
set API_TYPE=openai
```

#### 超时配置

```batch
:: 读取超时（秒）
set READ_TIMEOUT=180

:: 连接超时（秒）
set CONNECT_TIMEOUT=90
```

#### 数据集配置

```batch
:: 数据集目录
set DATASET_DIR=datasets\generated\token_based

:: 最大提示词长度
set MAX_PROMPT_LENGTH=18432
```

#### 日志配置

```batch
:: 每 N 个查询记录一次日志
set LOG_EVERY_N_QUERY=10
```

#### 虚拟环境配置

```batch
:: 虚拟环境路径
set VENV_PATH=D:\workspace\python\python-test\.venv1
```

### 配置文件优势

✅ **集中管理**：所有参数在一个文件中，便于维护  
✅ **自动命名**：运行目录和文件名自动使用 MODEL_NAME  
✅ **快速切换**：切换模型只需修改配置文件  
✅ **版本控制**：可以为不同模型创建不同的配置文件

### 运行目录命名规则

运行目录和文件会自动使用配置的模型名称：

```
results\evaluate-{MODEL_NAME}_{YYYYMMDD}_{HHMMSS}\
├── logs\evaluate-{MODEL_NAME}_{YYYYMMDD}_{HHMMSS}.log
├── databases\{MODEL_NAME}_tokens{size}_parallel{num}_{timestamp}.db
├── plots\
└── reports\
```

**示例**：
- MODEL_NAME=deepseek_R1 → `results\evaluate-deepseek_R1_20251222_143000\`
- MODEL_NAME=qwen3-14b → `results\evaluate-qwen3-14b_20251222_143000\`

## 🎯 最佳实践

### 1. 首次压测

编辑 `config\benchmark_config.bat`：

```batch
# 小规模测试
set TOKENS=512
set PARALLELS=1 5
set NUMBER_MULTIPLIER=10

# 验证流程正常后，再进行完整测试
```

### 2. 正式压测

编辑 `config\benchmark_config.bat`：

```batch
# 完整配置
set TOKENS=512 1024 2048 4096
set PARALLELS=1 5 10 15
set NUMBER_MULTIPLIER=50
set TEST_INTERVAL=15
```

### 3. 长时间测试

编辑 `config\benchmark_config.bat`：

```batch
# 大量请求
set NUMBER_MULTIPLIER=200
set TEST_INTERVAL=30
set MANUAL_CONFIRM=yes
```

### 4. 调试模式

编辑 `config\benchmark_config.bat`：

```batch
# 单个测试
set TOKENS=512
set PARALLELS=1
set NUMBER_MULTIPLIER=5
```

### 5. 切换模型

编辑 `config\benchmark_config.bat`：

```batch
# 切换到 qwen3-14b
set API_URL=http://10.193.103.19:10001/model-service/v1/chat/completions
set MODEL_NAME=qwen3-14b

# 切换到 deepseek_R1
set API_URL=http://10.193.103.19:10001/model-service-sc-ds/v1/chat/completions
set MODEL_NAME=deepseek_R1
```

## 📚 相关文档

- [环境配置指南](docs/01-环境配置.md)
- [数据集生成说明](docs/02-数据集生成.md)
- [压测使用指南](docs/03-压测运行.md)
- [结果分析说明](docs/04-结果分析.md)
- [常见问题解答](docs/05-常见问题.md)
- [参数详细说明](docs/06-参数说明.md)

## 🔗 快速链接

- [llmuses 官方文档](https://evalscope.readthedocs.io/)
- [主 README](README.md)
