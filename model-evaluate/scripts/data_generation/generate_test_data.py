#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成压测数据集
支持两种模式：
1. 按 token 数生成（mode='token'）
2. 按字符数生成（mode='char'）
"""
import json
import random
import os
import argparse

# 导入问题库和填充文本库
try:
    from questions_data import QUESTIONS
    from padding_data import PADDING_TEXTS
    print(f"✓ 已加载 {len(QUESTIONS)} 个问题和 {len(PADDING_TEXTS)} 段填充文本")
except ImportError:
    print("⚠ 警告：无法导入问题库和填充文本库，使用默认数据")
    # 默认数据（如果导入失败）
    QUESTIONS = [
        "请介绍一下人工智能的发展历史",
        "什么是机器学习？请详细解释",
        "深度学习和传统机器学习有什么区别？",
    ]
    PADDING_TEXTS = [
        "这是默认的填充文本。" * 100,
    ]


def estimate_tokens(text):
    """
    粗略估算文本的 token 数
    中文：约 1.5 字符 = 1 token
    英文：约 4 字符 = 1 token
    """
    chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
    other_chars = len(text) - chinese_chars
    return int(chinese_chars / 1.5 + other_chars / 4)


def generate_prompt_by_tokens(target_tokens):
    """
    按 token 数生成 prompt
    """
    # 随机选择一个问题
    question = random.choice(QUESTIONS)
    
    # 计算需要填充多少内容
    current_tokens = estimate_tokens(question)
    
    if current_tokens >= target_tokens:
        return question
    
    # 需要填充的 token 数
    needed_tokens = target_tokens - current_tokens
    
    # 随机打乱填充文本顺序，增加多样性
    padding_pool = PADDING_TEXTS.copy()
    random.shuffle(padding_pool)
    
    # 重复填充文本直到达到目标长度
    padding = ""
    while estimate_tokens(padding) < needed_tokens:
        # 循环使用填充文本
        for text in padding_pool:
            padding += text + "\n\n"
            if estimate_tokens(padding) >= needed_tokens:
                break
    
    # 组合问题和填充文本
    prompt = f"{question}\n\n背景信息：\n{padding}"
    
    # 微调到目标长度（允许10%误差）
    while estimate_tokens(prompt) > target_tokens * 1.1:
        prompt = prompt[:-100]
    
    return prompt.strip()


def generate_prompt_by_chars(target_chars):
    """
    按字符数生成 prompt
    """
    # 随机选择一个问题
    question = random.choice(QUESTIONS)
    
    # 计算需要填充多少字符
    current_chars = len(question)
    
    if current_chars >= target_chars:
        return question[:target_chars]
    
    # 需要填充的字符数
    needed_chars = target_chars - current_chars
    
    # 随机打乱填充文本顺序，增加多样性
    padding_pool = PADDING_TEXTS.copy()
    random.shuffle(padding_pool)
    
    # 重复填充文本直到达到目标长度
    padding = ""
    while len(padding) < needed_chars:
        # 循环使用填充文本
        for text in padding_pool:
            padding += text + "\n\n"
            if len(padding) >= needed_chars:
                break
    
    # 组合问题和填充文本
    prompt = f"{question}\n\n背景信息：\n{padding}"
    
    # 精确截断到目标字符数
    if len(prompt) > target_chars:
        prompt = prompt[:target_chars]
    
    return prompt.strip()



def generate_dataset(target_size, num_samples=100, output_dir="dataset", mode="token"):
    """
    生成数据集
    
    Args:
        target_size: 目标大小（token数或字符数，取决于mode）
        num_samples: 生成样本数量
        output_dir: 输出目录
        mode: 生成模式，'token' 或 'char'
    """
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    
    # 根据模式设置文件名
    if mode == "token":
        output_file = os.path.join(output_dir, f"{target_size}_tokens.jsonl")
    else:
        output_file = os.path.join(output_dir, f"{target_size}_chars.jsonl")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        for i in range(num_samples):
            # 根据模式生成 prompt
            if mode == "token":
                prompt = generate_prompt_by_tokens(target_size)
            else:
                prompt = generate_prompt_by_chars(target_size)
            
            data = {
                "prompt": prompt,
                "max_tokens": 512  # 生成的 token 数
            }
            f.write(json.dumps(data, ensure_ascii=False) + '\n')
    
    print(f"✓ 已生成 {num_samples} 条数据到 {output_file}")
    if mode == "token":
        print(f"  目标 prompt tokens: {target_size}")
    else:
        print(f"  目标 prompt 字符数: {target_size}")
    
    # 验证生成的数据
    with open(output_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        sample = json.loads(lines[0])
        actual_tokens = estimate_tokens(sample['prompt'])
        actual_chars = len(sample['prompt'])
        print(f"  实际 (第一条): ~{actual_tokens} tokens, {actual_chars} 字符")
        print(f"  数据去重率: {len(set(lines)) / len(lines) * 100:.1f}%")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='生成压测数据集')
    parser.add_argument('--mode', type=str, default='token', choices=['token', 'char'],
                        help='生成模式: token (按token数) 或 char (按字符数)')
    parser.add_argument('--sizes', type=str, default=None,
                        help='要生成的大小列表，逗号分隔，例如: 512,1024,2048')
    parser.add_argument('--num-samples', type=int, default=380,
                        help='每个文件生成的样本数量')
    parser.add_argument('--output-dir', type=str, default='../../datasets/generated/token_based',
                        help='输出目录（相对于脚本位置）')
    
    args = parser.parse_args()
    
    # 默认的大小配置
    if args.sizes:
        sizes = [int(s.strip()) for s in args.sizes.split(',')]
    else:
        if args.mode == 'token':
            sizes = [128,512, 1024, 2048, 4096, 6144, 8192, 10240]
        else:
            # 字符模式：大约是 token 的 1.5-2 倍
            sizes = [768, 1536, 3072, 6144, 9216, 12000, 15000, 22500]
    
    # 根据模式调整输出目录
    output_dir = args.output_dir
    if args.mode == 'char' and output_dir == '../../datasets/generated/token_based':
        output_dir = '../../datasets/generated/char_based'
    
    print(f"数据集将生成到目录: {output_dir}/")
    print(f"生成模式: {'按 Token 数' if args.mode == 'token' else '按字符数'}")
    print(f"每个文件样本数: {args.num_samples}")
    print("=" * 60)
    
    for size in sizes:
        print(f"\n生成 {size} {'tokens' if args.mode == 'token' else '字符'} 数据集...")
        generate_dataset(size, num_samples=args.num_samples, 
                        output_dir=output_dir, mode=args.mode)
    
    print("\n" + "=" * 60)
    print(f"✓ 所有数据集生成完成！位置: {output_dir}/")
    print(f"\n使用示例:")
    print(f"  按 token 生成: python generate_test_data.py --mode token")
    print(f"  按字符生成: python generate_test_data.py --mode char")
    print(f"  自定义大小: python generate_test_data.py --mode token --sizes 512,1024,2048")
    print(f"  自定义样本数: python generate_test_data.py --num-samples 200")
    print(f"  自定义输出: python generate_test_data.py --output-dir ../../datasets/custom")
