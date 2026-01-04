import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# 读取数据
df = pd.read_csv('results/benchmark_summary.csv')

# 创建图表目录
import os
os.makedirs('results/plots', exist_ok=True)

# ============ 图1: 首Token延迟热力图 ============
print("生成图1: 首Token延迟热力图...")
fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# 准备热力图数据
metrics = ['avg_ttft', 'p50_ttft', 'p80_ttft', 'p95_ttft']
titles = ['平均首Token延迟 (秒)', 'P50首Token延迟 (秒)', 'P80首Token延迟 (秒)', 'P95首Token延迟 (秒)']

for idx, (metric, title) in enumerate(zip(metrics, titles)):
    ax = axes[idx // 2, idx % 2]
    
    # 创建透视表
    pivot_data = df.pivot(index='tokens', columns='parallel', values=metric)
    
    # 绘制热力图
    sns.heatmap(pivot_data, annot=True, fmt='.3f', cmap='YlOrRd', 
                cbar_kws={'label': '延迟 (秒)'}, ax=ax, linewidths=0.5)
    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.set_xlabel('并发数', fontsize=12)
    ax.set_ylabel('上下文Token数', fontsize=12)

plt.tight_layout()
plt.savefig('results/plots/首Token延迟热力图.png', dpi=300, bbox_inches='tight')
print("  保存: results/plots/首Token延迟热力图.png")
plt.close()

# ============ 图2: 每秒Token数折线图 ============
print("生成图2: 每秒Token数折线图...")
fig, ax = plt.subplots(figsize=(12, 7))

# 按token数分组绘制
for tokens in df['tokens'].unique():
    subset = df[df['tokens'] == tokens].sort_values('parallel')
    ax.plot(subset['parallel'], subset['throughput'], 
            marker='o', linewidth=2, markersize=8, 
            label=f'上下文={tokens} tokens')

ax.set_xlabel('并发数', fontsize=12)
ax.set_ylabel('吞吐量 (tokens/秒)', fontsize=12)
ax.set_title('不同并发和上下文下的吞吐量', fontsize=14, fontweight='bold')
ax.legend(fontsize=11)
ax.grid(True, alpha=0.3)
ax.set_xticks(df['parallel'].unique())

plt.tight_layout()
plt.savefig('results/plots/吞吐量折线图.png', dpi=300, bbox_inches='tight')
print("  保存: results/plots/吞吐量折线图.png")
plt.close()

# ============ 图3: 首Token延迟折线图 ============
print("生成图3: 首Token延迟折线图...")
fig, ax = plt.subplots(figsize=(12, 7))

# 按token数分组绘制平均首Token延迟
for tokens in df['tokens'].unique():
    subset = df[df['tokens'] == tokens].sort_values('parallel')
    ax.plot(subset['parallel'], subset['avg_ttft'], 
            marker='o', linewidth=2, markersize=8, 
            label=f'上下文={tokens} tokens')

ax.set_xlabel('并发数', fontsize=12)
ax.set_ylabel('平均首Token延迟 (秒)', fontsize=12)
ax.set_title('不同并发和上下文下的首Token延迟', fontsize=14, fontweight='bold')
ax.legend(fontsize=11)
ax.grid(True, alpha=0.3)
ax.set_xticks(df['parallel'].unique())

plt.tight_layout()
plt.savefig('results/plots/首Token延迟折线图.png', dpi=300, bbox_inches='tight')
print("  保存: results/plots/首Token延迟折线图.png")
plt.close()

# ============ 图4: 首Token延迟分位数对比 ============
print("生成图4: 首Token延迟分位数对比...")
fig, axes = plt.subplots(1, 3, figsize=(18, 6))

for idx, tokens in enumerate(sorted(df['tokens'].unique())):
    ax = axes[idx]
    subset = df[df['tokens'] == tokens].sort_values('parallel')
    
    x = np.arange(len(subset))
    width = 0.2
    
    ax.bar(x - 1.5*width, subset['p50_ttft'], width, label='P50', alpha=0.8)
    ax.bar(x - 0.5*width, subset['p75_ttft'], width, label='P75', alpha=0.8)
    ax.bar(x + 0.5*width, subset['p80_ttft'], width, label='P80', alpha=0.8)
    ax.bar(x + 1.5*width, subset['p95_ttft'], width, label='P95', alpha=0.8)
    
    ax.set_xlabel('并发数', fontsize=11)
    ax.set_ylabel('首Token延迟 (秒)', fontsize=11)
    ax.set_title(f'上下文={tokens} tokens', fontsize=12, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(subset['parallel'])
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig('results/plots/首Token延迟分位数对比.png', dpi=300, bbox_inches='tight')
print("  保存: results/plots/首Token延迟分位数对比.png")
plt.close()

# ============ 图5: 吞吐量热力图 ============
print("生成图5: 吞吐量热力图...")
fig, ax = plt.subplots(figsize=(10, 6))

pivot_data = df.pivot(index='tokens', columns='parallel', values='throughput')
sns.heatmap(pivot_data, annot=True, fmt='.1f', cmap='YlGnBu', 
            cbar_kws={'label': '吞吐量 (tokens/秒)'}, ax=ax, linewidths=0.5)
ax.set_title('不同并发和上下文下的吞吐量热力图', fontsize=14, fontweight='bold')
ax.set_xlabel('并发数', fontsize=12)
ax.set_ylabel('上下文Token数', fontsize=12)

plt.tight_layout()
plt.savefig('results/plots/吞吐量热力图.png', dpi=300, bbox_inches='tight')
print("  保存: results/plots/吞吐量热力图.png")
plt.close()

# ============ 图6: 综合对比图 ============
print("生成图6: 综合对比图...")
fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# 子图1: 吞吐量 vs 并发数
ax = axes[0, 0]
for tokens in df['tokens'].unique():
    subset = df[df['tokens'] == tokens].sort_values('parallel')
    ax.plot(subset['parallel'], subset['throughput'], 
            marker='o', linewidth=2, markersize=8, 
            label=f'{tokens} tokens')
ax.set_xlabel('并发数', fontsize=11)
ax.set_ylabel('吞吐量 (tokens/秒)', fontsize=11)
ax.set_title('吞吐量 vs 并发数', fontsize=12, fontweight='bold')
ax.legend(fontsize=10)
ax.grid(True, alpha=0.3)

# 子图2: 平均首Token延迟 vs 并发数
ax = axes[0, 1]
for tokens in df['tokens'].unique():
    subset = df[df['tokens'] == tokens].sort_values('parallel')
    ax.plot(subset['parallel'], subset['avg_ttft'], 
            marker='s', linewidth=2, markersize=8, 
            label=f'{tokens} tokens')
ax.set_xlabel('并发数', fontsize=11)
ax.set_ylabel('平均首Token延迟 (秒)', fontsize=11)
ax.set_title('平均首Token延迟 vs 并发数', fontsize=12, fontweight='bold')
ax.legend(fontsize=10)
ax.grid(True, alpha=0.3)

# 子图3: P95首Token延迟 vs 并发数
ax = axes[1, 0]
for tokens in df['tokens'].unique():
    subset = df[df['tokens'] == tokens].sort_values('parallel')
    ax.plot(subset['parallel'], subset['p95_ttft'], 
            marker='^', linewidth=2, markersize=8, 
            label=f'{tokens} tokens')
ax.set_xlabel('并发数', fontsize=11)
ax.set_ylabel('P95首Token延迟 (秒)', fontsize=11)
ax.set_title('P95首Token延迟 vs 并发数', fontsize=12, fontweight='bold')
ax.legend(fontsize=10)
ax.grid(True, alpha=0.3)

# 子图4: 吞吐量 vs 上下文大小
ax = axes[1, 1]
for parallel in sorted(df['parallel'].unique()):
    subset = df[df['parallel'] == parallel].sort_values('tokens')
    ax.plot(subset['tokens'], subset['throughput'], 
            marker='D', linewidth=2, markersize=8, 
            label=f'并发={parallel}')
ax.set_xlabel('上下文Token数', fontsize=11)
ax.set_ylabel('吞吐量 (tokens/秒)', fontsize=11)
ax.set_title('吞吐量 vs 上下文大小', fontsize=12, fontweight='bold')
ax.legend(fontsize=10)
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('results/plots/综合性能对比.png', dpi=300, bbox_inches='tight')
print("  保存: results/plots/综合性能对比.png")
plt.close()

print("\n所有图表生成完成！")
print("图表保存在: results/plots/ 目录下")
