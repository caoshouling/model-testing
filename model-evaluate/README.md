# 模型性能压测工具

大语言模型性能压测与分析的完整工具集，支持自动化测试、数据分析和可视化报告生成。

## 📋 目录

- [快速开始](#快速开始)
- [功能特性](#功能特性)
- [目录结构](#目录结构)
- [使用指南](#使用指南)
- [配置说明](#配置说明)
- [常见问题](#常见问题)
- [工作流程](WORKFLOW.md) ⭐

## 🚀 快速开始

### 1. 环境检查

首次使用前，运行环境检查工具：

```bash
check_environment.bat
```

这会检查：
- 虚拟环境是否存在
- Python 及必要的包（llmuses、matplotlib、seaborn、pandas、numpy）
- 数据集是否已生成

### 2. 生成测试数据集

如果数据集不存在，运行：

```bash
regenerate_dataset.bat
```

默认配置：
- 样本数：380 条/文件
- Token 大小：512, 1024, 2048, 4096
- 编码：UTF-8

**可选：验证数据集**

```bash
python scripts\tools\diagnose_dataset.py
```

这会检查数据集的编码、格式和内容是否正确。

### 3. 运行压测与分析

一键完成压测和分析：

```bash
run_benchmark_and_analyze.bat
```

脚本会自动：
1. 检查环境和依赖
2. 创建带时间戳的结果目录
3. 运行性能压测
4. 解析日志提取数据
5. 生成性能图表和报告

## ✨ 功能特性

### 压测功能
- ✅ 多种 Token 大小测试（512/1024/2048/4096）
- ✅ 多并发级别测试（1/5/10/15）
- ✅ 流式响应支持
- ✅ 自动重试和错误处理
- ✅ 详细的日志记录

### 数据分析
- ✅ 自动解析压测日志
- ✅ 提取关键性能指标
- ✅ 计算吞吐量和每秒 tokens 数
- ✅ 分位数统计（P50/P75/P80/P95）
- ✅ CSV 格式数据导出

### 可视化报告
- ✅ 首 Token 延迟热力图
- ✅ 吞吐量折线图
- ✅ 每秒 tokens 数折线图
- ✅ 性能综合对比图
- ✅ 高清 PNG 图表输出

## 📁 目录结构

```
model-evaluate/
├── README.md                           # 主文档（本文件）
├── WORKFLOW.md                         # 工作流程指南
├── check_environment.bat               # 环境检查工具
├── regenerate_dataset.bat              # 数据集生成工具
├── run_benchmark_and_analyze.bat       # 一键压测与分析
├── move_databases.bat                  # 数据库文件整理工具
│
├── config/                             # 配置文件目录
│   └── benchmark_config.bat            # 统一配置文件 ⭐
│
├── docs/                               # 详细文档
│   ├── 01-环境配置.md                  # 环境配置指南
│   ├── 02-数据集生成.md                # 数据集生成说明
│   ├── 03-压测运行.md                  # 压测使用指南
│   ├── 04-结果分析.md                  # 结果分析说明
│   ├── 05-常见问题.md                  # 常见问题解答
│   └── 06-参数说明.md                  # llmuses 参数详解
│
├── scripts/                            # 脚本目录
│   ├── benchmark/                      # 压测脚本
│   │   └── evaluate-Qwen3-14B.bat
│   ├── data_generation/                # 数据生成脚本
│   │   ├── generate_test_data.py
│   │   ├── questions_data.py
│   │   └── padding_data.py
│   ├── analysis/                       # 分析脚本
│   │   └── analyze_and_plot.py
│   └── tools/                          # 工具脚本
│       └── diagnose_dataset.py
│
├── datasets/                           # 数据集目录
│   └── generated/
│       ├── token_based/                # 按 token 数生成的数据集
│       └── char_based/                 # 按字符数生成的数据集
│
└── results/                            # 结果目录
    └── evaluate-Qwen3-14B_m_YYYYMMDD_HHMMSS/
        ├── logs/                       # 压测日志
        ├── databases/                  # 数据库文件
        ├── plots/                      # 性能图表
        └── reports/                    # 分析报告
```

## 📖 使用指南

### 基础使用

**完整流程（推荐）**：
```bash
# 1. 检查环境
check_environment.bat

# 2. 生成数据集（首次运行）
regenerate_dataset.bat

# 3. 运行压测和分析
run_benchmark_and_analyze.bat
```

### 高级使用

**自定义压测参数**：

编辑 `config\benchmark_config.bat`：

```batch
:: Token 大小配置（空格分隔）
set TOKENS=512 1024 2048 4096 6144 8192

:: 并发数配置（空格分隔）
set PARALLELS=1 5 10 15 20 30

:: 请求数倍数（实际请求数 = 并发数 × 倍数）
set NUMBER_MULTIPLIER=50

:: 超时设置（秒）
set READ_TIMEOUT=180
set CONNECT_TIMEOUT=90
```

**自定义数据集**：

```bash
cd scripts\data_generation
python generate_test_data.py --mode token --num-samples 500 --sizes 512,1024,2048
```

**单独运行分析**：

```bash
# 分析最新的运行目录
python scripts\analysis\analyze_and_plot.py

# 分析指定的运行目录
python scripts\analysis\analyze_and_plot.py evaluate-Qwen3-14B_m_20251221_180214

# 查看帮助
python scripts\analysis\analyze_and_plot.py --help
```

**诊断数据集**：

```bash
python scripts\tools\diagnose_dataset.py
```

## ⚙️ 配置说明

### 统一配置文件

**所有测试参数现在集中在 `config\benchmark_config.bat` 中管理**，无需修改主脚本。

#### 基础配置

编辑 `config\benchmark_config.bat`：

```batch
:: 测试参数
set TOKENS=128 512 1024 2048 4096
set PARALLELS=1 5 10 15
set NUMBER_MULTIPLIER=10
set TEST_INTERVAL=10
set MANUAL_CONFIRM=no

:: 模型服务配置
set API_URL=http://10.193.103.19:10001/model-service-sc-ds/v1/chat/completions
set MODEL_NAME=deepseek_R1
set API_TYPE=openai

:: 超时配置
set READ_TIMEOUT=180
set CONNECT_TIMEOUT=90

:: 数据集配置
set DATASET_DIR=datasets\generated\token_based
set MAX_PROMPT_LENGTH=18432

:: 虚拟环境路径
set VENV_PATH=D:\workspace\python\python-test\.venv1
```

#### 切换模型

只需修改配置文件中的两个参数：

```batch
# 切换到 qwen3-14b
set API_URL=http://10.193.103.19:10001/model-service/v1/chat/completions
set MODEL_NAME=qwen3-14b

# 切换到 deepseek_R1
set API_URL=http://10.193.103.19:10001/model-service-sc-ds/v1/chat/completions
set MODEL_NAME=deepseek_R1
```

运行目录和文件会自动使用 `MODEL_NAME`：
- 运行目录：`results\evaluate-{MODEL_NAME}_{timestamp}\`
- 日志文件：`evaluate-{MODEL_NAME}_{timestamp}.log`
- 数据库文件：`{MODEL_NAME}_tokens{size}_parallel{num}_{timestamp}.db`

### 数据集配置

修改 `scripts/data_generation/generate_test_data.py`：

```python
# 默认样本数
parser.add_argument('--num-samples', type=int, default=380)

# 默认 Token 大小
sizes = [512, 1024, 2048, 4096, 6144, 8000, 10000, 15000]
```

## 📊 性能指标说明

### 关键指标

| 指标 | 说明 | 计算方式 |
|------|------|----------|
| **吞吐量** | 系统总的输出 tokens/秒 | 直接从 llmuses 获取 |
| **每秒 tokens 数** | 单个并发的输出 tokens/秒 | 吞吐量 ÷ 并发数 |
| **首 Token 延迟** | 从请求到收到第一个 token 的时间 | 平均值和分位数 |
| **请求延迟** | 完整请求的响应时间 | 平均值和分位数 |

### 生成的图表

1. **首 Token 延迟热力图** - 4 个子图展示平均、P50、P80、P95 延迟
2. **吞吐量折线图** - 不同配置下的吞吐量对比
3. **首 Token 延迟折线图** - 延迟随并发数的变化
4. **吞吐量热力图** - 二维热力图展示
5. **每秒 tokens 数折线图** - 单并发性能对比
6. **综合性能对比** - 4 个子图综合展示

## ❓ 常见问题

### Q: 中文乱码问题
**A**: 确保：
1. 数据集使用 UTF-8 编码生成
2. 运行 `regenerate_dataset.bat` 重新生成数据集
3. 使用 `python scripts\tools\diagnose_dataset.py` 诊断

### Q: 分析脚本失败
**A**: 
1. 运行 `check_environment.bat` 检查依赖
2. 手动安装缺失的包：`pip install matplotlib seaborn pandas numpy`
3. 查看详细错误：`python scripts\analysis\analyze_and_plot.py`

### Q: 如何重新分析历史数据
**A**: 
使用目录名参数：
```bash
python scripts\analysis\analyze_and_plot.py evaluate-Qwen3-14B_m_20251221_180214
```
脚本会重新生成该目录下的所有图表和报告。

### Q: 超时错误
**A**: 
1. 增加超时时间（`--read-timeout` 和 `--connect-timeout`）
2. 减少并发数或请求数
3. 检查网络和服务器状态

### Q: 数据库文件位置错误
**A**: 
1. 新版本会自动移动到正确位置
2. 手动整理旧文件：`move_databases.bat`

## 📚 详细文档

更多详细信息请查看 `docs/` 目录：

- [环境配置指南](docs/01-环境配置.md)
- [数据集生成说明](docs/02-数据集生成.md)
- [压测使用指南](docs/03-压测运行.md)
- [结果分析说明](docs/04-结果分析.md)
- [常见问题解答](docs/05-常见问题.md)
- [参数详细说明](docs/06-参数说明.md)

## 🔗 相关链接

- [llmuses 文档](https://evalscope.readthedocs.io/zh-cn/latest/user_guides/stress_test/quick_start.html)
- [项目 GitHub](https://github.com/your-repo)

## 📝 更新日志

### v2.1 (2025-12-22)
- ✨ 新增统一配置文件 `config\benchmark_config.bat`
- ✨ 运行目录和文件自动使用模型名称
- ✨ 支持快速切换不同模型
- 📝 更新文档说明配置文件使用方法

### v2.0 (2025-12-21)
- ✨ 新增一键压测与分析功能
- ✨ 新增环境检查工具
- ✨ 新增数据集诊断工具
- ✨ 自动管理数据库文件位置
- ✨ 新增"每秒 tokens 数"指标
- 🐛 修复中文编码问题
- 🐛 修复日志解析问题
- 📝 重构文档结构

### v1.0 (2025-12-20)
- 🎉 初始版本发布
