"""
一键生成所有性能分析报告和图表
"""
import subprocess
import sys
import os

def run_script(script_name, description):
    """运行Python脚本"""
    print(f"\n{'='*60}")
    print(f"正在执行: {description}")
    print(f"脚本: {script_name}")
    print('='*60)
    
    try:
        result = subprocess.run(
            [sys.executable, script_name],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='ignore'
        )
        
        if result.stdout:
            print(result.stdout)
        
        if result.returncode != 0:
            print(f"错误: {result.stderr}")
            return False
        
        print(f"✓ {description} 完成")
        return True
        
    except Exception as e:
        print(f"✗ 执行失败: {e}")
        return False

def main():
    print("="*60)
    print("模型性能分析报告生成工具")
    print("="*60)
    
    # 检查日志文件是否存在
    log_file = 'results/evaluate-Qwen3-14B_m_20251220_222806.log'
    if not os.path.exists(log_file):
        print(f"\n错误: 找不到日志文件 {log_file}")
        print("请确保已运行性能测试并生成日志文件")
        return
    
    print(f"\n找到日志文件: {log_file}")
    
    # 步骤1: 提取数据
    success = run_script('analyze_results.py', '步骤1: 从日志提取性能数据')
    if not success:
        print("\n数据提取失败，终止执行")
        return
    
    # 步骤2: 生成图表
    success = run_script('plot_performance.py', '步骤2: 生成性能分析图表')
    if not success:
        print("\n图表生成失败")
        return
    
    # 完成
    print("\n" + "="*60)
    print("所有报告生成完成！")
    print("="*60)
    print("\n生成的文件:")
    print("  1. results/benchmark_summary.csv - 性能数据汇总")
    print("  2. results/plots/首Token延迟热力图.png")
    print("  3. results/plots/吞吐量折线图.png")
    print("  4. results/plots/首Token延迟折线图.png")
    print("  5. results/plots/首Token延迟分位数对比.png")
    print("  6. results/plots/吞吐量热力图.png")
    print("  7. results/plots/综合性能对比.png")
    print("  8. results/性能分析报告.md - 详细分析报告")
    print("\n请查看 results/性能分析报告.md 了解详细分析结果")

if __name__ == '__main__':
    main()
