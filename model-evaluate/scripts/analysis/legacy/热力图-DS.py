import seaborn as sns
import matplotlib.pyplot as plt
import pandas as pd

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 使用黑体
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 数据提取（包含1024、2048、4096和8000 Token的压测数据）
data = [
    # Token=1024
    {'Token数': 1024, '并发数': 10, '50%首Token': 0.6327, '75%首Token': 0.8791, '80%首Token': 1.0026, '95%首Token': 1.8696, '平均首Token': 0.703},
    {'Token数': 1024, '并发数': 20, '50%首Token': 0.4790, '75%首Token': 0.9036, '80%首Token': 0.9059, '95%首Token': 1.5285, '平均首Token': 0.686},
    {'Token数': 1024, '并发数': 30, '50%首Token': 0.5396, '75%首Token': 1.1677, '80%首Token': 1.1718, '95%首Token': 1.8416, '平均首Token': 0.755},
    {'Token数': 1024, '并发数': 40, '50%首Token': 0.4235, '75%首Token': 1.0664, '80%首Token': 1.4189, '95%首Token': 2.4136, '平均首Token': 0.810},
    # Token=2048
    {'Token数': 2048, '并发数': 10, '50%首Token': 1.0511, '75%首Token': 1.1647, '80%首Token': 1.3047, '95%首Token': 1.6015, '平均首Token': 0.864},
    {'Token数': 2048, '并发数': 20, '50%首Token': 0.7737, '75%首Token': 1.5318, '80%首Token': 1.7820, '95%首Token': 2.8015, '平均首Token': 1.043},
    {'Token数': 2048, '并发数': 30, '50%首Token': 0.5754, '75%首Token': 0.8898, '80%首Token': 1.0241, '95%首Token': 3.5642, '平均首Token': 0.921},
    {'Token数': 2048, '并发数': 40, '50%首Token': 0.6124, '75%首Token': 1.4473, '80%首Token': 1.8286, '95%首Token': 4.6374, '平均首Token': 1.218},
    # Token=4096
    {'Token数': 4096, '并发数': 10, '50%首Token': 1.1401, '75%首Token': 1.8230, '80%首Token': 1.9209, '95%首Token': 2.9427, '平均首Token': 1.353},
    {'Token数': 4096, '并发数': 20, '50%首Token': 1.1099, '75%首Token': 2.3186, '80%首Token': 3.0702, '95%首Token': 5.2452, '平均首Token': 1.727},
    {'Token数': 4096, '并发数': 30, '50%首Token': 1.3051, '75%首Token': 2.9677, '80%首Token': 3.7216, '95%首Token': 7.3321, '平均首Token': 2.284},
    {'Token数': 4096, '并发数': 40, '50%首Token': 0.6299, '75%首Token': 3.4047, '80%首Token': 5.0435, '95%首Token': 9.6174, '平均首Token': 2.287},
    # Token=8000
    {'Token数': 8000, '并发数': 10, '50%首Token': 1.0584, '75%首Token': 2.3017, '80%首Token': 2.9383, '95%首Token': 5.0363, '平均首Token': 1.745},
    {'Token数': 8000, '并发数': 20, '50%首Token': 1.0167, '75%首Token': 3.4901, '80%首Token': 5.0626, '95%首Token': 9.7691, '平均首Token': 2.599},
    {'Token数': 8000, '并发数': 30, '50%首Token': 1.0334, '75%首Token': 4.6113, '80%首Token': 10.3728, '95%首Token': 17.9865, '平均首Token': 4.398},
    {'Token数': 8000, '并发数': 40, '50%首Token': 1.4023, '75%首Token': 6.1101, '80%首Token': 9.2742, '95%首Token': 18.6763, '平均首Token': 4.443},
]

# 转换为DataFrame
df = pd.DataFrame(data)

# 创建索引（Token数+并发数）
df['索引'] = df['Token数'].astype(str) + 'Token_并发' + df['并发数'].astype(str)
df.set_index('索引', inplace=True)

# 选择热力图的列
columns = ['50%首Token', '75%首Token', '80%首Token', '95%首Token', '平均首Token']

# 绘制包含所有指标的热力图
plt.figure(figsize=(12, 14))  # 调整尺寸以适应更多行
sns.heatmap(df[columns], annot=True, fmt='.2f', cmap='Reds', cbar_kws={'label': '时间 (秒)'})

# 设置标题和标签
plt.title('数产Deepseek-R1 - 大模型性能测试-热力图')
plt.xlabel('指标')
plt.ylabel('Token数_并发数')

# 保存图表
plt.tight_layout()
plt.savefig('数产Deepseek-R1 - 大模型性能测试-热力图.png')
plt.close()

print("热力图已生成，保存为PNG文件：")
print("- 数产Deepseek-R1 - 大模型性能测试-热力图.png")