#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动分析压测结果并生成图表
支持新的目录结构: results/evaluate-{MODEL_NAME}_YYYYMMDD_HHMMSS/

使用方法:
  python analyze_and_plot.py                    # 默认分析最新的目录
  python analyze_and_plot.py <目录名>            # 分析指定的目录
  python analyze_and_plot.py evaluate-deepseek_R1_20251222_143000
"""
import re
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import os
import sys
import glob
import argparse

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

def find_latest_run_dir():
    """查找最新的运行目录（支持任意模型名称，按时间戳排序）"""
    pattern = 'results/evaluate-*'
    dirs = glob.glob(pattern)
    if not dirs:
        print("错误: 未找到任何运行目录")
        print("提示: 运行目录应该匹配模式 'results/evaluate-*'")
        return None
    
    # 提取时间戳并排序
    # 目录格式: results/evaluate-{MODEL_NAME}_{YYYYMMDD}_{HHMMSS}
    def extract_timestamp(dir_path):
        """从目录名中提取时间戳用于排序"""
        basename = os.path.basename(dir_path)
        # 从后往前提取最后两个下划线分隔的部分（日期和时间）
        parts = basename.split('_')
        if len(parts) >= 2:
            # 取最后两部分作为时间戳: YYYYMMDD_HHMMSS
            try:
                timestamp = parts[-2] + parts[-1]  # 合并为 YYYYMMDDHHMMSS
                return timestamp
            except:
                return '0'
        return '0'
    
    # 按时间戳排序，返回最新的
    latest = sorted(dirs, key=extract_timestamp)[-1]
    print(f"找到最新运行目录: {latest}")
    return latest

def find_specific_run_dir(dir_name):
    """查找指定的运行目录（支持任意模型名称）
    
    Args:
        dir_name: 目录名称，可以是完整路径或仅目录名
                 例如: "evaluate-deepseek_R1_20251222_143000" 
                      或 "results/evaluate-deepseek_R1_20251222_143000"
    
    Returns:
        完整的目录路径，如果找不到则返回 None
    """
    # 如果已经包含 results/ 前缀，直接使用
    if dir_name.startswith('results/'):
        full_path = dir_name
    else:
        # 否则添加 results/ 前缀
        full_path = os.path.join('results', dir_name)
    
    # 检查目录是否存在
    if os.path.isdir(full_path):
        print(f"找到指定运行目录: {full_path}")
        return full_path
    else:
        print(f"错误: 目录不存在: {full_path}")
        # 列出可用的目录供参考（按时间戳排序）
        pattern = 'results/evaluate-*'
        dirs = glob.glob(pattern)
        if dirs:
            # 按时间戳排序
            def extract_timestamp(dir_path):
                basename = os.path.basename(dir_path)
                parts = basename.split('_')
                if len(parts) >= 2:
                    try:
                        return parts[-2] + parts[-1]
                    except:
                        return '0'
                return '0'
            
            sorted_dirs = sorted(dirs, key=extract_timestamp)
            print("\n可用的运行目录（按时间排序）:")
            for d in sorted_dirs:
                print(f"  - {os.path.basename(d)}")
        return None

def parse_log_file(log_file):
    """解析日志文件提取性能数据"""
    print(f"\n正在解析日志文件: {log_file}")
    
    data = []
    with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
        
        # 查找所有测试配置 - 支持中英文两种格式
        test_pattern = r'(?:Running test|测试): tokens=(\d+), parallel=(\d+)'
        tests = re.findall(test_pattern, content)
        print(f"找到 {len(tests)} 个测试配置")
        
        # 分割每个测试的内容块
        blocks = re.split(r'(?:Running test|测试): tokens=\d+, parallel=\d+', content)[1:]
        
        # 解析每个测试块
        for i, (tokens, parallel) in enumerate(tests):
            if i >= len(blocks):
                continue
                
            block = blocks[i]
            
            # 查找 Benchmarking summary
            summary_match = re.search(
                r'Benchmarking summary:.*?'
                r'Number of concurrency: (\d+).*?'
                r'Throughput\(average output tokens per second\): ([\d.]+).*?'
                r'Average time to first token: ([\d.]+)',
                block, re.DOTALL
            )
            
            if not summary_match:
                print(f"  警告: 未找到测试 tokens={tokens}, parallel={parallel} 的 summary")
                continue
            
            concurrency = summary_match.group(1)
            throughput = summary_match.group(2)
            avg_ttft = summary_match.group(3)
            
            # 尝试查找分位数（可能不存在）
            percentile_match = re.search(
                r'Percentile of time to first token:.*?'
                r'p50: ([\d.]+).*?'
                r'p75: ([\d.]+).*?'
                r'p80: ([\d.]+).*?'
                r'p95: ([\d.]+)',
                block, re.DOTALL
            )
            
            if percentile_match:
                p50 = percentile_match.group(1)
                p75 = percentile_match.group(2)
                p80 = percentile_match.group(3)
                p95 = percentile_match.group(4)
            else:
                # 如果没有分位数，使用平均值作为估计
                p50 = avg_ttft
                p75 = avg_ttft
                p80 = avg_ttft
                p95 = avg_ttft
                print(f"  注意: tokens={tokens}, parallel={parallel} 无分位数数据，使用平均值")
            
            # 计算每秒tokens数 = Throughput / Number of concurrency
            tokens_per_second = float(throughput) / float(concurrency)
            
            data.append({
                'tokens': int(tokens),
                'parallel': int(parallel),
                'throughput': float(throughput),
                'tokens_per_second': tokens_per_second,
                'avg_ttft': float(avg_ttft),
                'p50_ttft': float(p50),
                'p75_ttft': float(p75),
                'p80_ttft': float(p80),
                'p95_ttft': float(p95)
            })
    
    if not data:
        print("警告: 未能从日志中提取到性能数据")
        print("提示: 请确保日志中包含完整的 'Benchmarking summary' 部分")
        return None
    
    df = pd.DataFrame(data)
    print(f"✓ 成功提取 {len(df)} 条性能记录")
    return df

def save_summary(df, output_dir):
    """保存数据摘要"""
    csv_file = os.path.join(output_dir, 'reports', 'benchmark_summary.csv')
    df.to_csv(csv_file, index=False, encoding='utf-8-sig')
    print(f"✓ 数据摘要已保存: {csv_file}")

def generate_plots(df, output_dir):
    """生成所有性能图表"""
    plots_dir = os.path.join(output_dir, 'plots')
    os.makedirs(plots_dir, exist_ok=True)
    
    print(f"\n开始生成图表，保存到: {plots_dir}")
    
    # 图1: 首Token延迟热力图
    print("  生成: 首Token延迟热力图...")
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    metrics = ['avg_ttft', 'p50_ttft', 'p80_ttft', 'p95_ttft']
    titles = ['平均首Token延迟 (秒)', 'P50首Token延迟 (秒)', 'P80首Token延迟 (秒)', 'P95首Token延迟 (秒)']
    
    for idx, (metric, title) in enumerate(zip(metrics, titles)):
        ax = axes[idx // 2, idx % 2]
        pivot_data = df.pivot(index='tokens', columns='parallel', values=metric)
        
        # 使用自定义注释来确保所有数值都显示
        annot_data = pivot_data.copy()
        annot_labels = annot_data.map(lambda x: f'{x:.3f}' if pd.notna(x) else '')
        
        sns.heatmap(pivot_data, annot=annot_labels, fmt='', cmap='YlOrRd', 
                    cbar_kws={'label': '延迟 (秒)'}, ax=ax, linewidths=0.5,
                    annot_kws={'fontsize': 10, 'weight': 'bold'})
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel('并发数', fontsize=12)
        ax.set_ylabel('上下文Token数', fontsize=12)
    
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, '首Token延迟热力图.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 图2: 吞吐量折线图
    print("  生成: 吞吐量折线图...")
    fig, ax = plt.subplots(figsize=(12, 7))
    for tokens in sorted(df['tokens'].unique()):
        subset = df[df['tokens'] == tokens].sort_values('parallel')
        line = ax.plot(subset['parallel'], subset['throughput'], 
                marker='o', linewidth=2, markersize=8, 
                label=f'上下文={tokens} tokens')
        # 添加数值标签
        for x, y in zip(subset['parallel'], subset['throughput']):
            ax.annotate(f'{y:.1f}', (x, y), textcoords="offset points", 
                       xytext=(0, 8), ha='center', fontsize=9)
    
    ax.set_xlabel('并发数', fontsize=12)
    ax.set_ylabel('吞吐量 (tokens/秒)', fontsize=12)
    ax.set_title('不同并发和上下文下的吞吐量', fontsize=14, fontweight='bold')
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)
    ax.set_xticks(sorted(df['parallel'].unique()))
    
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, '吞吐量折线图.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 图3: 首Token延迟折线图
    print("  生成: 首Token延迟折线图...")
    fig, ax = plt.subplots(figsize=(12, 7))
    for tokens in sorted(df['tokens'].unique()):
        subset = df[df['tokens'] == tokens].sort_values('parallel')
        ax.plot(subset['parallel'], subset['avg_ttft'], 
                marker='o', linewidth=2, markersize=8, 
                label=f'上下文={tokens} tokens')
        # 添加数值标签
        for x, y in zip(subset['parallel'], subset['avg_ttft']):
            ax.annotate(f'{y:.3f}', (x, y), textcoords="offset points", 
                       xytext=(0, 8), ha='center', fontsize=9)
    
    ax.set_xlabel('并发数', fontsize=12)
    ax.set_ylabel('平均首Token延迟 (秒)', fontsize=12)
    ax.set_title('不同并发和上下文下的首Token延迟', fontsize=14, fontweight='bold')
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)
    ax.set_xticks(sorted(df['parallel'].unique()))
    
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, '首Token延迟折线图.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 图4: 吞吐量热力图
    print("  生成: 吞吐量热力图...")
    fig, ax = plt.subplots(figsize=(10, 6))
    pivot_data = df.pivot(index='tokens', columns='parallel', values='throughput')
    
    # 使用自定义注释来确保所有数值都显示
    annot_data = pivot_data.copy()
    annot_labels = annot_data.map(lambda x: f'{x:.1f}' if pd.notna(x) else '')
    
    sns.heatmap(pivot_data, annot=annot_labels, fmt='', cmap='YlGnBu', 
                cbar_kws={'label': '吞吐量 (tokens/秒)'}, ax=ax, linewidths=0.5,
                annot_kws={'fontsize': 11, 'weight': 'bold'})
    ax.set_title('不同并发和上下文下的吞吐量热力图', fontsize=14, fontweight='bold')
    ax.set_xlabel('并发数', fontsize=12)
    ax.set_ylabel('上下文Token数', fontsize=12)
    
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, '吞吐量热力图.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 图5: 每秒tokens数折线图（新增）
    print("  生成: 每秒tokens数折线图...")
    fig, ax = plt.subplots(figsize=(12, 7))
    for tokens in sorted(df['tokens'].unique()):
        subset = df[df['tokens'] == tokens].sort_values('parallel')
        ax.plot(subset['parallel'], subset['tokens_per_second'], 
                marker='o', linewidth=2, markersize=8, 
                label=f'上下文={tokens} tokens')
        # 添加数值标签
        for x, y in zip(subset['parallel'], subset['tokens_per_second']):
            ax.annotate(f'{y:.1f}', (x, y), textcoords="offset points", 
                       xytext=(0, 8), ha='center', fontsize=9)
    
    ax.set_xlabel('并发数', fontsize=12)
    ax.set_ylabel('每秒tokens数 (tokens/秒)', fontsize=12)
    ax.set_title('不同并发和上下文下的每秒tokens数', fontsize=14, fontweight='bold')
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)
    ax.set_xticks(sorted(df['parallel'].unique()))
    
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, '每秒tokens数折线图.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 图5.5: 每秒tokens数热力图（新增）
    print("  生成: 每秒tokens数热力图...")
    fig, ax = plt.subplots(figsize=(10, 6))
    pivot_data = df.pivot(index='tokens', columns='parallel', values='tokens_per_second')
    
    # 使用自定义注释来确保所有数值都显示
    annot_data = pivot_data.copy()
    annot_labels = annot_data.map(lambda x: f'{x:.1f}' if pd.notna(x) else '')
    
    sns.heatmap(pivot_data, annot=annot_labels, fmt='', cmap='RdYlGn', 
                cbar_kws={'label': '每秒tokens数 (tokens/秒)'}, ax=ax, linewidths=0.5,
                annot_kws={'fontsize': 11, 'weight': 'bold'})
    ax.set_title('不同并发和上下文下的每秒tokens数热力图', fontsize=14, fontweight='bold')
    ax.set_xlabel('并发数', fontsize=12)
    ax.set_ylabel('上下文Token数', fontsize=12)
    
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, '每秒tokens数热力图.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 图6: 综合对比图
    print("  生成: 综合性能对比...")
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # 子图1: 吞吐量 vs 并发数
    ax = axes[0, 0]
    for tokens in sorted(df['tokens'].unique()):
        subset = df[df['tokens'] == tokens].sort_values('parallel')
        ax.plot(subset['parallel'], subset['throughput'], 
                marker='o', linewidth=2, markersize=8, label=f'{tokens} tokens')
        # 添加数值标签
        for x, y in zip(subset['parallel'], subset['throughput']):
            ax.annotate(f'{y:.0f}', (x, y), textcoords="offset points", 
                       xytext=(0, 5), ha='center', fontsize=8)
    ax.set_xlabel('并发数', fontsize=11)
    ax.set_ylabel('吞吐量 (tokens/秒)', fontsize=11)
    ax.set_title('吞吐量 vs 并发数', fontsize=12, fontweight='bold')
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    
    # 子图2: 每秒tokens数 vs 并发数（新增）
    ax = axes[0, 1]
    for tokens in sorted(df['tokens'].unique()):
        subset = df[df['tokens'] == tokens].sort_values('parallel')
        ax.plot(subset['parallel'], subset['tokens_per_second'], 
                marker='s', linewidth=2, markersize=8, label=f'{tokens} tokens')
        # 添加数值标签
        for x, y in zip(subset['parallel'], subset['tokens_per_second']):
            ax.annotate(f'{y:.0f}', (x, y), textcoords="offset points", 
                       xytext=(0, 5), ha='center', fontsize=8)
    ax.set_xlabel('并发数', fontsize=11)
    ax.set_ylabel('每秒tokens数 (tokens/秒)', fontsize=11)
    ax.set_title('每秒tokens数 vs 并发数', fontsize=12, fontweight='bold')
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    
    # 子图3: P95首Token延迟 vs 并发数
    ax = axes[1, 0]
    for tokens in sorted(df['tokens'].unique()):
        subset = df[df['tokens'] == tokens].sort_values('parallel')
        ax.plot(subset['parallel'], subset['p95_ttft'], 
                marker='^', linewidth=2, markersize=8, label=f'{tokens} tokens')
        # 添加数值标签
        for x, y in zip(subset['parallel'], subset['p95_ttft']):
            ax.annotate(f'{y:.2f}', (x, y), textcoords="offset points", 
                       xytext=(0, 5), ha='center', fontsize=8)
    ax.set_xlabel('并发数', fontsize=11)
    ax.set_ylabel('P95首Token延迟 (秒)', fontsize=11)
    ax.set_title('P95首Token延迟 vs 并发数', fontsize=12, fontweight='bold')
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    
    # 子图4: 每秒tokens数 vs 上下文大小（修改）
    ax = axes[1, 1]
    for parallel in sorted(df['parallel'].unique()):
        subset = df[df['parallel'] == parallel].sort_values('tokens')
        ax.plot(subset['tokens'], subset['tokens_per_second'], 
                marker='D', linewidth=2, markersize=8, label=f'并发={parallel}')
        # 添加数值标签
        for x, y in zip(subset['tokens'], subset['tokens_per_second']):
            ax.annotate(f'{y:.0f}', (x, y), textcoords="offset points", 
                       xytext=(0, 5), ha='center', fontsize=8)
    ax.set_xlabel('上下文Token数', fontsize=11)
    ax.set_ylabel('每秒tokens数 (tokens/秒)', fontsize=11)
    ax.set_title('每秒tokens数 vs 上下文大小', fontsize=12, fontweight='bold')
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, '综合性能对比.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"✓ 所有图表已生成")

def main():
    print("="*60)
    print("模型性能自动分析工具")
    print("="*60)
    
    # 解析命令行参数
    parser = argparse.ArgumentParser(
        description='分析模型压测结果并生成图表',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s                                        # 分析最新的运行目录
  %(prog)s evaluate-deepseek_R1_20251222_143000   # 分析指定的运行目录
  %(prog)s evaluate-qwen3-14b_20251222_150000     # 分析其他模型的运行目录
        """
    )
    parser.add_argument(
        'dir_name',
        nargs='?',  # 可选参数
        default=None,
        help='指定要分析的运行目录名称（可选，默认使用最新的目录）'
    )
    
    args = parser.parse_args()
    
    try:
        # 根据参数决定使用哪个目录
        if args.dir_name:
            print(f"\n使用指定目录: {args.dir_name}")
            run_dir = find_specific_run_dir(args.dir_name)
        else:
            print("\n未指定目录，自动查找最新的运行目录...")
            run_dir = find_latest_run_dir()
        
        if not run_dir:
            print("\n错误: 未找到运行目录")
            print("提示: 请确保已运行压测脚本生成结果")
            sys.exit(1)
        
        # 查找日志文件
        log_pattern = os.path.join(run_dir, 'logs', '*.log')
        log_files = glob.glob(log_pattern)
        
        if not log_files:
            print(f"\n错误: 在 {run_dir}/logs/ 中未找到日志文件")
            print("提示: 请检查压测是否成功完成")
            sys.exit(1)
        
        log_file = log_files[0]  # 使用第一个日志文件
        
        # 解析日志
        df = parse_log_file(log_file)
        if df is None or len(df) == 0:
            print("\n错误: 无法提取性能数据")
            print("可能原因:")
            print("  1. 日志文件中没有完整的 'Benchmarking summary' 部分")
            print("  2. 压测可能失败或被中断")
            print("  3. 日志格式不符合预期")
            print(f"\n请检查日志文件: {log_file}")
            sys.exit(1)
        
        # 保存摘要
        save_summary(df, run_dir)
        
        # 生成图表
        generate_plots(df, run_dir)
        
        # 输出总结
        print("\n" + "="*60)
        print("分析完成！")
        print("="*60)
        print(f"\n结果位置: {run_dir}/")
        print(f"  - 数据摘要: {run_dir}/reports/benchmark_summary.csv")
        print(f"  - 图表目录: {run_dir}/plots/")
        print(f"  - 日志文件: {log_file}")
        print("\n生成的图表:")
        print("  1. 首Token延迟热力图.png")
        print("  2. 吞吐量折线图.png")
        print("  3. 首Token延迟折线图.png")
        print("  4. 吞吐量热力图.png")
        print("  5. 每秒tokens数折线图.png")
        print("  6. 每秒tokens数热力图.png")
        print("  7. 综合性能对比.png")
        print("\n说明:")
        print("  - 吞吐量: 系统总的输出tokens/秒")
        print("  - 每秒tokens数: 单个并发的输出tokens/秒 (吞吐量/并发数)")
        
    except Exception as e:
        print(f"\n错误: 分析过程中发生异常")
        print(f"异常信息: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()
