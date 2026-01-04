import re
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# 读取日志文件
log_file = 'results/evaluate-Qwen3-14B_m_20251220_222806.log'

# 解析日志文件
data = []
with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
    content = f.read()
    
    # 查找所有测试配置
    test_pattern = r'Running test: tokens=(\d+), parallel=(\d+)'
    tests = re.findall(test_pattern, content)
    
    # 查找所有Benchmarking summary部分
    summary_pattern = r'Benchmarking summary:.*?Number of concurrency: (\d+).*?Throughput\(average output tokens per second\): ([\d.]+).*?Average time to first token: ([\d.]+).*?Percentile of time to first token:.*?p50: ([\d.]+).*?p75: ([\d.]+).*?p80: ([\d.]+).*?p95: ([\d.]+)'
    summaries = re.findall(summary_pattern, content, re.DOTALL)
    
    # 组合数据
    for i, (tokens, parallel) in enumerate(tests):
        if i < len(summaries):
            concurrency, throughput, avg_ttft, p50, p75, p80, p95 = summaries[i]
            data.append({
                'tokens': int(tokens),
                'parallel': int(parallel),
                'throughput': float(throughput),
                'avg_ttft': float(avg_ttft),
                'p50_ttft': float(p50),
                'p75_ttft': float(p75),
                'p80_ttft': float(p80),
                'p95_ttft': float(p95)
            })

# 转换为DataFrame
df = pd.DataFrame(data)
print("提取的数据:")
print(df)
print(f"\n总共提取了 {len(df)} 条记录")

# 保存为CSV
df.to_csv('results/benchmark_summary.csv', index=False, encoding='utf-8-sig')
print("\n数据已保存到: results/benchmark_summary.csv")
