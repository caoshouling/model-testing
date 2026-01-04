import seaborn as sns
import matplotlib.pyplot as plt
import pandas as pd

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 使用黑体
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 数据提取
data = [
    # Token=512
    {'Token数': 512, '并发数': 10, '50%首Token': 0.3894, '75%首Token': 0.5325, '80%首Token': 0.7400, '95%首Token': 2.3307, '平均首Token': 0.765},
    {'Token数': 512, '并发数': 20, '50%首Token': 0.5064, '75%首Token': 3.9757, '80%首Token': 3.9760, '95%首Token': 3.9782, '平均首Token': 1.789},
    {'Token数': 512, '并发数': 30, '50%首Token': 0.6254, '75%首Token': 3.7864, '80%首Token': 5.9306, '95%首Token': 5.9447, '平均首Token': 2.509},
    {'Token数': 512, '并发数': 40, '50%首Token': 0.7408, '75%首Token': 5.9771, '80%首Token': 5.9793, '95%首Token': 7.8068, '平均首Token': 3.393},
    # Token=1024
    {'Token数': 1024, '并发数': 1, '50%首Token': 0.7338, '75%首Token': 0.8103, '80%首Token': 1.5024, '95%首Token': 2.1625, '平均首Token': 0.898},
    {'Token数': 1024, '并发数': 10, '50%首Token': 0.6629, '75%首Token': 0.9891, '80%首Token': 4.0060, '95%首Token': 4.0076, '平均首Token': 1.408},
    {'Token数': 1024, '并发数': 20, '50%首Token': 0.9447, '75%首Token': 6.4734, '80%首Token': 6.4749, '95%首Token': 7.8637, '平均首Token': 3.076},
    {'Token数': 1024, '并发数': 30, '50%首Token': 2.1240, '75%首Token': 6.6327, '80%首Token': 11.2997, '95%首Token': 11.3105, '平均首Token': 4.711},
    # Token=2048
    {'Token数': 2048, '并发数': 1, '50%首Token': 1.0390, '75%首Token': 1.1099, '80%首Token': 1.6462, '95%首Token': 1.9579, '平均首Token': 1.150},
    {'Token数': 2048, '并发数': 5, '50%首Token': 1.1531, '75%首Token': 1.7216, '80%首Token': 4.4056, '95%首Token': 4.4066, '平均首Token': 1.774},
    {'Token数': 2048, '并发数': 10, '50%首Token': 1.0336, '75%首Token': 1.5656, '80%首Token': 6.5730, '95%首Token': 7.9743, '平均首Token': 2.341},
    {'Token数': 2048, '并发数': 15, '50%首Token': 1.6859, '75%首Token': 7.0940, '80%首Token': 7.0952, '95%首Token': 11.7317, '平均首Token': 4.031},
    {'Token数': 2048, '并发数': 20, '50%首Token': 6.3409, '75%首Token': 11.8488, '80%首Token': 11.8522, '95%首Token': 15.2265, '平均首Token': 5.898},
    # Token=4096
    {'Token数': 4096, '并发数': 1, '50%首Token': 2.1811, '75%首Token': 2.6610, '80%首Token': 3.2898, '95%首Token': 3.7584, '平均首Token': 2.375},
    {'Token数': 4096, '并发数': 5, '50%首Token': 1.9125, '75%首Token': 3.6276, '80%首Token': 3.6296, '95%首Token': 8.3638, '平均首Token': 3.103},
    {'Token数': 4096, '并发数': 10, '50%首Token': 1.9341, '75%首Token': 3.3722, '80%首Token': 3.4386, '95%首Token': 16.4181, '平均首Token': 3.808},
    {'Token数': 4096, '并发数': 15, '50%首Token': 13.5268, '75%首Token': 19.6326, '80%首Token': 20.9865, '95%首Token': 38.6995, '平均首Token': 16.410},
    # Token=8000
    {'Token数': 8000, '并发数': 1, '50%首Token': 3.8530, '75%首Token': 3.8871, '80%首Token': 3.8921, '95%首Token': 4.3556, '平均首Token': 3.852},
    {'Token数': 8000, '并发数': 2, '50%首Token': 3.8438, '75%首Token': 4.3534, '80%首Token': 10.2573, '95%首Token': 10.2593, '平均首Token': 5.156},
    {'Token数': 8000, '并发数': 5, '50%首Token': 3.8876, '75%首Token': 7.6729, '80%首Token': 11.2330, '95%首Token': 18.3653, '平均首Token': 6.421}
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
plt.title('vLLM性能热力图 - 首次token时间')
plt.xlabel('指标')
plt.ylabel('Token数_并发数')

# 保存图表
plt.tight_layout()
plt.savefig('赣州14B - 大模型性能测试-热力图.png')
plt.close()

print("热力图已生成，保存为PNG文件：")
print("- 大模型性能测试-热力图.png")