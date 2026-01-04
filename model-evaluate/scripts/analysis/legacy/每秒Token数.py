import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 使用SimHei字体（Windows常用）
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 数据整理
data = [
    {"tokens": 512, "parallel": 10, "throughput": 100.825, "concurrency": 10},
    {"tokens": 512, "parallel": 20, "throughput": 131.632, "concurrency": 20},
    {"tokens": 512, "parallel": 30, "throughput": 157.149, "concurrency": 30},
    {"tokens": 512, "parallel": 40, "throughput": 186.977, "concurrency": 40},
    {"tokens": 1024, "parallel": 1, "throughput": 36.223, "concurrency": 1},
    {"tokens": 1024, "parallel": 10, "throughput": 91.590, "concurrency": 10},
    {"tokens": 1024, "parallel": 20, "throughput": 118.643, "concurrency": 20},
    {"tokens": 1024, "parallel": 30, "throughput": 129.262, "concurrency": 30},
    {"tokens": 2048, "parallel": 1, "throughput": 34.198, "concurrency": 1},
    {"tokens": 2048, "parallel": 5, "throughput": 74.435, "concurrency": 5},
    {"tokens": 2048, "parallel": 10, "throughput": 75.390, "concurrency": 10},
    {"tokens": 2048, "parallel": 15, "throughput": 91.055, "concurrency": 15},
    {"tokens": 2048, "parallel": 20, "throughput": 90.303, "concurrency": 20},
    {"tokens": 4096, "parallel": 1, "throughput": 28.121, "concurrency": 1},
    {"tokens": 4096, "parallel": 5, "throughput": 55.294, "concurrency": 5},
    {"tokens": 4096, "parallel": 10, "throughput": 54.469, "concurrency": 10},
    {"tokens": 4096, "parallel": 15, "throughput": 62.636, "concurrency": 15},
    {"tokens": 8000, "parallel": 1, "throughput": 25.896, "concurrency": 1},
    {"tokens": 8000, "parallel": 2, "throughput": 33.047, "concurrency": 2},
    {"tokens": 8000, "parallel": 5, "throughput": 40.106, "concurrency": 5},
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
plt.ylabel('每秒Token数')
plt.title('每秒Token数')
plt.legend()
plt.grid(True)
plt.xticks(sorted(set([entry["parallel"] for entry in data])))
plt.tight_layout()

# 保存并显示
plt.savefig('每秒Token数-折线图.png')
plt.show()