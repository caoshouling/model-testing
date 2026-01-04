"""
模型性能对比分析工具
支持多个模型的 benchmark_summary.csv 文件对比分析
生成柱状图、热力图、折线图
"""

import json
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from datetime import datetime

# 设置中文字体支持
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False


class ModelComparator:
    def __init__(self, config_path='config.json'):
        """初始化模型对比器"""
        # 确保配置文件路径正确
        script_dir = Path(__file__).parent
        if not Path(config_path).is_absolute():
            config_path = script_dir / config_path
        self.config_path = config_path
        self.config = self._load_config()
        self.data = {}
        self.output_dir = None
        
    def _load_config(self):
        """加载配置文件"""
        with open(self.config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def load_data(self):
        """加载所有模型的数据"""
        base_dir = Path(__file__).parent.parent
        
        for model in self.config['models']:
            model_name = model['name']
            csv_path = base_dir / model['path']
            
            if not csv_path.exists():
                print(f"警告: 文件不存在 - {csv_path}")
                continue
            
            df = pd.read_csv(csv_path)
            df['model'] = model_name
            self.data[model_name] = df
            print(f"已加载: {model_name} - {len(df)} 条记录")
        
        if not self.data:
            raise ValueError("没有成功加载任何数据")
        
        return self
    
    def prepare_output_dir(self):
        """准备输出目录"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        script_dir = Path(__file__).parent
        output_base = script_dir / self.config.get('output_dir', 'outputs')
        self.output_dir = output_base / f"comparison_{timestamp}"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        print(f"输出目录: {self.output_dir}")
        return self
    
    def get_combined_data(self):
        """合并所有模型数据"""
        return pd.concat(self.data.values(), ignore_index=True)
    
    def plot_throughput_comparison(self):
        """绘制吞吐量对比柱状图"""
        combined_df = self.get_combined_data()
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('模型吞吐量对比分析', fontsize=16, fontweight='bold')
        
        # 1. 按 tokens 分组的吞吐量对比
        ax = axes[0, 0]
        pivot_data = combined_df.pivot_table(
            values='throughput', 
            index='tokens', 
            columns='model', 
            aggfunc='mean'
        )
        pivot_data.plot(kind='bar', ax=ax, width=0.8)
        ax.set_title('不同 Token 长度下的平均吞吐量', fontsize=12)
        ax.set_xlabel('Token 数量')
        ax.set_ylabel('吞吐量 (tokens/s)')
        ax.legend(title='模型')
        ax.grid(axis='y', alpha=0.3)
        
        # 2. 按并发数分组的吞吐量对比
        ax = axes[0, 1]
        pivot_data = combined_df.pivot_table(
            values='throughput', 
            index='parallel', 
            columns='model', 
            aggfunc='mean'
        )
        pivot_data.plot(kind='bar', ax=ax, width=0.8)
        ax.set_title('不同并发数下的平均吞吐量', fontsize=12)
        ax.set_xlabel('并发数')
        ax.set_ylabel('吞吐量 (tokens/s)')
        ax.legend(title='模型')
        ax.grid(axis='y', alpha=0.3)
        
        # 3. tokens_per_second 对比
        ax = axes[1, 0]
        pivot_data = combined_df.pivot_table(
            values='tokens_per_second', 
            index='tokens', 
            columns='model', 
            aggfunc='mean'
        )
        pivot_data.plot(kind='bar', ax=ax, width=0.8)
        ax.set_title('每秒处理 Token 数对比', fontsize=12)
        ax.set_xlabel('Token 数量')
        ax.set_ylabel('Tokens/秒')
        ax.legend(title='模型')
        ax.grid(axis='y', alpha=0.3)
        
        # 4. 综合性能得分（吞吐量 * tokens）
        ax = axes[1, 1]
        combined_df['performance_score'] = combined_df['throughput'] * combined_df['tokens']
        pivot_data = combined_df.pivot_table(
            values='performance_score', 
            index='parallel', 
            columns='model', 
            aggfunc='mean'
        )
        pivot_data.plot(kind='bar', ax=ax, width=0.8)
        ax.set_title('综合性能得分对比 (吞吐量×Token数)', fontsize=12)
        ax.set_xlabel('并发数')
        ax.set_ylabel('性能得分')
        ax.legend(title='模型')
        ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        output_path = self.output_dir / 'throughput_comparison.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"已保存: {output_path}")
        plt.close()
    
    def plot_latency_heatmap(self):
        """绘制延迟热力图"""
        latency_metrics = ['avg_ttft', 'p50_ttft', 'p75_ttft', 'p95_ttft']
        metric_titles = ['平均 TTFT', 'P50 TTFT', 'P75 TTFT', 'P95 TTFT']
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('模型延迟热力图对比', fontsize=16, fontweight='bold')
        
        for idx, (metric, title) in enumerate(zip(latency_metrics, metric_titles)):
            ax = axes[idx // 2, idx % 2]
            
            # 为每个模型创建热力图数据
            heatmap_data = []
            model_names = []
            
            for model_name, df in self.data.items():
                # 使用 pivot 而不是 pivot_table，避免聚合问题
                try:
                    pivot = df.pivot(
                        index='tokens',
                        columns='parallel',
                        values=metric
                    )
                except ValueError:
                    # 如果有重复值，使用 pivot_table
                    pivot = df.pivot_table(
                        values=metric,
                        index='tokens',
                        columns='parallel',
                        aggfunc='mean'
                    )
                heatmap_data.append(pivot)
                model_names.append(model_name)
            
            # 合并所有模型数据用于对比
            if len(heatmap_data) > 0:
                combined_heatmap = pd.concat(heatmap_data, keys=model_names)
                
                # 调试信息
                print(f"  {title} - 数据形状: {combined_heatmap.shape}, 数据类型: {combined_heatmap.dtypes.unique()}")
                print(f"  数据范围: {combined_heatmap.min().min():.3f} - {combined_heatmap.max().max():.3f}")
                print(f"  NaN 数量: {combined_heatmap.isna().sum().sum()}")
                
                # 确保数据是数值类型
                combined_heatmap = combined_heatmap.astype(float)
                
                # 创建自定义注释 - 对 NaN 显示空字符串
                annot_labels = combined_heatmap.copy()
                for i in range(len(annot_labels)):
                    for j in range(len(annot_labels.columns)):
                        val = annot_labels.iloc[i, j]
                        if pd.notna(val):
                            annot_labels.iloc[i, j] = f'{val:.3f}'
                        else:
                            annot_labels.iloc[i, j] = ''
                
                # 绘制热力图 - 使用自定义标签
                sns.heatmap(
                    combined_heatmap,
                    annot=annot_labels,
                    fmt='',
                    cmap='YlOrRd',
                    ax=ax,
                    cbar_kws={'label': '延迟 (秒)'},
                    linewidths=0.5,
                    annot_kws={'fontsize': 8},
                    vmin=combined_heatmap.min().min(),
                    vmax=combined_heatmap.max().max(),
                    mask=combined_heatmap.isna()  # 遮罩 NaN 值
                )
                ax.set_title(f'{title} 延迟热力图', fontsize=12, fontweight='bold')
                ax.set_xlabel('并发数', fontsize=11)
                ax.set_ylabel('模型 - Token数', fontsize=11)
        
        plt.tight_layout()
        output_path = self.output_dir / 'latency_heatmap.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"已保存: {output_path}")
        plt.close()
    
    def plot_performance_lines(self):
        """绘制性能折线图"""
        combined_df = self.get_combined_data()
        
        fig, axes = plt.subplots(2, 3, figsize=(18, 10))
        fig.suptitle('模型性能趋势折线图', fontsize=16, fontweight='bold')
        
        # 1. 吞吐量随 tokens 变化
        ax = axes[0, 0]
        for model_name in self.data.keys():
            model_data = combined_df[combined_df['model'] == model_name]
            grouped = model_data.groupby('tokens')['throughput'].mean()
            ax.plot(grouped.index, grouped.values, marker='o', label=model_name, linewidth=2)
        ax.set_title('吞吐量 vs Token数', fontsize=11)
        ax.set_xlabel('Token 数量')
        ax.set_ylabel('吞吐量 (tokens/s)')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # 2. 吞吐量随并发数变化
        ax = axes[0, 1]
        for model_name in self.data.keys():
            model_data = combined_df[combined_df['model'] == model_name]
            grouped = model_data.groupby('parallel')['throughput'].mean()
            ax.plot(grouped.index, grouped.values, marker='s', label=model_name, linewidth=2)
        ax.set_title('吞吐量 vs 并发数', fontsize=11)
        ax.set_xlabel('并发数')
        ax.set_ylabel('吞吐量 (tokens/s)')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # 3. 平均 TTFT 随 tokens 变化
        ax = axes[0, 2]
        for model_name in self.data.keys():
            model_data = combined_df[combined_df['model'] == model_name]
            grouped = model_data.groupby('tokens')['avg_ttft'].mean()
            ax.plot(grouped.index, grouped.values, marker='^', label=model_name, linewidth=2)
        ax.set_title('平均 TTFT vs Token数', fontsize=11)
        ax.set_xlabel('Token 数量')
        ax.set_ylabel('TTFT (秒)')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # 4. P95 TTFT 随并发数变化
        ax = axes[1, 0]
        for model_name in self.data.keys():
            model_data = combined_df[combined_df['model'] == model_name]
            grouped = model_data.groupby('parallel')['p95_ttft'].mean()
            ax.plot(grouped.index, grouped.values, marker='d', label=model_name, linewidth=2)
        ax.set_title('P95 TTFT vs 并发数', fontsize=11)
        ax.set_xlabel('并发数')
        ax.set_ylabel('P95 TTFT (秒)')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # 5. tokens_per_second 随 tokens 变化
        ax = axes[1, 1]
        for model_name in self.data.keys():
            model_data = combined_df[combined_df['model'] == model_name]
            grouped = model_data.groupby('tokens')['tokens_per_second'].mean()
            ax.plot(grouped.index, grouped.values, marker='*', label=model_name, linewidth=2)
        ax.set_title('Tokens/秒 vs Token数', fontsize=11)
        ax.set_xlabel('Token 数量')
        ax.set_ylabel('Tokens/秒')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # 6. 效率对比（throughput / parallel）
        ax = axes[1, 2]
        for model_name in self.data.keys():
            model_data = combined_df[combined_df['model'] == model_name].copy()
            model_data['efficiency'] = model_data['throughput'] / model_data['parallel']
            grouped = model_data.groupby('tokens')['efficiency'].mean()
            ax.plot(grouped.index, grouped.values, marker='p', label=model_name, linewidth=2)
        ax.set_title('单并发效率 vs Token数', fontsize=11)
        ax.set_xlabel('Token 数量')
        ax.set_ylabel('效率 (throughput/parallel)')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        output_path = self.output_dir / 'performance_lines.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"已保存: {output_path}")
        plt.close()
    
    def generate_summary_report(self):
        """生成汇总报告"""
        combined_df = self.get_combined_data()
        
        report_lines = []
        report_lines.append("=" * 80)
        report_lines.append("模型性能对比汇总报告")
        report_lines.append("=" * 80)
        report_lines.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append(f"对比模型数: {len(self.data)}")
        report_lines.append("")
        
        for model_name, df in self.data.items():
            report_lines.append(f"\n{'=' * 80}")
            report_lines.append(f"模型: {model_name}")
            report_lines.append(f"{'=' * 80}")
            report_lines.append(f"数据记录数: {len(df)}")
            report_lines.append(f"Token 范围: {df['tokens'].min()} - {df['tokens'].max()}")
            report_lines.append(f"并发范围: {df['parallel'].min()} - {df['parallel'].max()}")
            report_lines.append("")
            report_lines.append("关键指标:")
            report_lines.append(f"  平均吞吐量: {df['throughput'].mean():.2f} tokens/s")
            report_lines.append(f"  最大吞吐量: {df['throughput'].max():.2f} tokens/s")
            report_lines.append(f"  平均 TTFT: {df['avg_ttft'].mean():.3f} 秒")
            report_lines.append(f"  平均 P95 TTFT: {df['p95_ttft'].mean():.3f} 秒")
            report_lines.append(f"  平均 tokens/秒: {df['tokens_per_second'].mean():.2f}")
        
        # 模型排名
        report_lines.append(f"\n{'=' * 80}")
        report_lines.append("模型排名")
        report_lines.append(f"{'=' * 80}")
        
        ranking = combined_df.groupby('model').agg({
            'throughput': 'mean',
            'avg_ttft': 'mean',
            'tokens_per_second': 'mean'
        }).round(2)
        
        report_lines.append("\n按平均吞吐量排名:")
        for idx, (model, row) in enumerate(ranking.sort_values('throughput', ascending=False).iterrows(), 1):
            report_lines.append(f"  {idx}. {model}: {row['throughput']:.2f} tokens/s")
        
        report_lines.append("\n按平均延迟排名 (越低越好):")
        for idx, (model, row) in enumerate(ranking.sort_values('avg_ttft').iterrows(), 1):
            report_lines.append(f"  {idx}. {model}: {row['avg_ttft']:.3f} 秒")
        
        report_lines.append("\n" + "=" * 80)
        
        report_text = "\n".join(report_lines)
        
        # 保存报告
        report_path = self.output_dir / 'summary_report.txt'
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_text)
        print(f"已保存: {report_path}")
        
        # 同时打印到控制台
        print("\n" + report_text)
        
        # 保存合并的 CSV
        csv_path = self.output_dir / 'combined_data.csv'
        combined_df.to_csv(csv_path, index=False, encoding='utf-8-sig')
        print(f"已保存: {csv_path}")
    
    def run(self):
        """运行完整的对比分析"""
        print("开始模型对比分析...")
        print("-" * 80)
        
        self.load_data()
        self.prepare_output_dir()
        
        print("\n生成图表...")
        self.plot_throughput_comparison()
        self.plot_latency_heatmap()
        self.plot_performance_lines()
        
        print("\n生成汇总报告...")
        self.generate_summary_report()
        
        print("\n" + "=" * 80)
        print(f"分析完成! 所有结果已保存到: {self.output_dir}")
        print("=" * 80)


if __name__ == '__main__':
    comparator = ModelComparator('config.json')
    comparator.run()
