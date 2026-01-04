"""调试热力图问题"""
import json
import pandas as pd
from pathlib import Path

# 加载配置
with open('config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

base_dir = Path(__file__).parent.parent

print("=" * 80)
print("调试热力图数据")
print("=" * 80)

for model in config['models']:
    model_name = model['name']
    csv_path = base_dir / model['path']
    
    print(f"\n模型: {model_name}")
    print(f"路径: {csv_path}")
    print(f"文件存在: {csv_path.exists()}")
    
    if csv_path.exists():
        df = pd.read_csv(csv_path)
        print(f"数据形状: {df.shape}")
        print(f"列名: {list(df.columns)}")
        print(f"tokens 值: {sorted(df['tokens'].unique())}")
        print(f"parallel 值: {sorted(df['parallel'].unique())}")
        
        # 测试 pivot
        try:
            pivot = df.pivot(index='tokens', columns='parallel', values='avg_ttft')
            print(f"Pivot 成功，形状: {pivot.shape}")
            print(f"Pivot 数据:\n{pivot}")
        except Exception as e:
            print(f"Pivot 失败: {e}")
    else:
        print("文件不存在！")

print("\n" + "=" * 80)
