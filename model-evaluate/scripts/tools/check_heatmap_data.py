#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查热力图数据
"""
import pandas as pd
import sys

if len(sys.argv) > 1:
    csv_file = sys.argv[1]
else:
    csv_file = 'results/evaluate-qwen3-14b_20251222_133609/reports/benchmark_summary.csv'

print(f"读取文件: {csv_file}\n")

# 读取CSV
df = pd.read_csv(csv_file)

print("=" * 60)
print("原始数据:")
print("=" * 60)
print(df)
print()

print("=" * 60)
print("数据统计:")
print("=" * 60)
print(f"总记录数: {len(df)}")
print(f"Token大小: {sorted(df['tokens'].unique())}")
print(f"并发数: {sorted(df['parallel'].unique())}")
print()

print("=" * 60)
print("热力图数据 - 平均首Token延迟 (avg_ttft):")
print("=" * 60)
pivot_avg = df.pivot(index='tokens', columns='parallel', values='avg_ttft')
print(pivot_avg)
print()

print("=" * 60)
print("热力图数据 - P50首Token延迟 (p50_ttft):")
print("=" * 60)
pivot_p50 = df.pivot(index='tokens', columns='parallel', values='p50_ttft')
print(pivot_p50)
print()

print("=" * 60)
print("热力图数据 - 吞吐量 (throughput):")
print("=" * 60)
pivot_throughput = df.pivot(index='tokens', columns='parallel', values='throughput')
print(pivot_throughput)
print()

print("=" * 60)
print("检查是否有缺失值:")
print("=" * 60)
print(f"avg_ttft 缺失值: {pivot_avg.isna().sum().sum()}")
print(f"p50_ttft 缺失值: {pivot_p50.isna().sum().sum()}")
print(f"throughput 缺失值: {pivot_throughput.isna().sum().sum()}")
