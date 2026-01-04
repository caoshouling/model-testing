# 模型性能对比分析工具

## 功能说明

这个工具用于对比分析多个模型的 benchmark 性能数据，支持：
- 读取多个模型的 `benchmark_summary.csv` 文件
- 生成柱状图、热力图、折线图
- 输出详细的对比分析报告

## 使用方法

### 1. 配置模型

编辑 `config.json` 文件，添加要对比的模型：

```json
{
  "models": [
    {
      "name": "模型名称1",
      "path": "results/evaluate-xxx/reports/benchmark_summary.csv"
    },
    {
      "name": "模型名称2",
      "path": "results/evaluate-yyy/reports/benchmark_summary.csv"
    }
  ],
  "output_dir": "model_comparison/outputs"
}
```

### 2. 运行分析

```bash
cd model-evaluate
python model_comparison/compare_models.py
```

或者使用提供的批处理文件：

```bash
cd model-evaluate
model_comparison\run_comparison.bat
```

### 3. 查看结果

结果会保存在 `model_comparison/outputs/comparison_YYYYMMDD_HHMMSS/` 目录下：

- `throughput_comparison.png` - 吞吐量对比柱状图
- `latency_heatmap.png` - 延迟热力图
- `performance_lines.png` - 性能趋势折线图
- `summary_report.txt` - 文字汇总报告
- `combined_data.csv` - 合并后的原始数据

## 生成的图表说明

### 1. 吞吐量对比柱状图 (throughput_comparison.png)
- 不同 Token 长度下的平均吞吐量
- 不同并发数下的平均吞吐量
- 每秒处理 Token 数对比
- 综合性能得分对比

### 2. 延迟热力图 (latency_heatmap.png)
- AVG TTFT 延迟热力图
- P50 TTFT 延迟热力图
- P75 TTFT 延迟热力图
- P95 TTFT 延迟热力图

### 3. 性能趋势折线图 (performance_lines.png)
- 吞吐量 vs Token数
- 吞吐量 vs 并发数
- 平均 TTFT vs Token数
- P95 TTFT vs 并发数
- Tokens/秒 vs Token数
- 单并发效率 vs Token数

## 配置说明

### config.json 参数

- `models`: 模型列表
  - `name`: 模型显示名称（会显示在图表中）
  - `path`: benchmark_summary.csv 文件的相对路径（相对于 model-evaluate 目录）
- `output_dir`: 输出目录（相对于 model_comparison 目录）

## 依赖安装

```bash
pip install pandas matplotlib seaborn
```

## 注意事项

1. 确保所有模型的 CSV 文件格式一致
2. 路径使用相对路径，相对于 `model-evaluate` 目录
3. 模型名称会显示在所有图表中，建议使用简短易懂的名称
4. 如果某个文件不存在，会跳过该模型并继续处理其他模型
