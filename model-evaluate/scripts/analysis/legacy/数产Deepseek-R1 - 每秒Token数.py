import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import matplotlib.ticker as ticker

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 使用SimHei字体（Windows常用）
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 数据整理（包含1024、2048、4096和8000 Token的压测数据）
data = [
    # Token=1024
    {"tokens": 1024, "parallel": 10, "throughput": 416.955, "concurrency": 10},
    {"tokens": 1024, "parallel": 20, "throughput": 752.603, "concurrency": 20},
    {"tokens": 1024, "parallel": 30, "throughput": 955.343, "concurrency": 30},
    {"tokens": 1024, "parallel": 40, "throughput": 1036.217, "concurrency": 40},
    # Token=2048
    {"tokens": 2048, "parallel": 10, "throughput": 379.605, "concurrency": 10},
    {"tokens": 2048, "parallel": 20, "throughput": 604.464, "concurrency": 20},
    {"tokens": 2048, "parallel": 30, "throughput": 834.811, "concurrency": 30},
    {"tokens": 2048, "parallel": 40, "throughput": 855.933, "concurrency": 40},
    # Token=4096
    {"tokens": 4096, "parallel": 10, "throughput": 336.987, "concurrency": 10},
    {"tokens": 4096, "parallel": 20, "throughput": 559.507, "concurrency": 20},
    {"tokens": 4096, "parallel": 30, "throughput": 674.314, "concurrency": 30},
    {"tokens": 4096, "parallel": 40, "throughput": 759.276, "concurrency": 40},
    # Token=8000
    {"tokens": 8000, "parallel": 10, "throughput": 304.692, "concurrency": 10},
    {"tokens": 8000, "parallel": 20, "throughput": 383.615, "concurrency": 20},
    {"tokens": 8000, "parallel": 30, "throughput": 460.291, "concurrency": 30},
    {"tokens": 8000, "parallel": 40, "throughput": 478.996, "concurrency": 40},
]

# 按token数分组
token_groups = {}
for entry in data:
    tokens = entry["tokens"]
    if tokens not in token_groups:
        token_groups[tokens] = []
    # 计算每个请求的吞吐量
    throughput_per_request = entry["throughput"] / entry["concurrency"]
    token_groups[tokens].append({
        "parallel": entry["parallel"],
        "throughput_per_request": throughput_per_request
    })

# 绘制折线图
plt.figure(figsize=(10, 6))
for tokens, entries in token_groups.items():
    # 按并发数排序
    entries.sort(key=lambda x: x["parallel"])
    parallels = [entry["parallel"] for entry in entries]
    throughputs = [entry["throughput_per_request"] for entry in entries]
    plt.plot(parallels, throughputs, marker='o', label=f'输入Token数={tokens}')

# 设置图表属性
plt.xlabel('并发数')
plt.ylabel('每请求每秒Token数')
plt.title('每请求每秒Token数')
plt.legend()
plt.grid(True)
plt.xticks(sorted(set([entry["parallel"] for entry in data])))
plt.gca().yaxis.set_major_locator(ticker.MultipleLocator(5))  # 设置Y轴刻度间隔为5

plt.tight_layout()

# 保存图表
plt.savefig('数产Deepseek-R1 - 每秒Token数-折线图.png')
plt.close()