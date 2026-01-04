#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据集诊断工具
检查数据集文件的编码、格式和内容
"""
import json
import os
import glob
import sys

def check_file(filepath):
    """检查单个文件"""
    print(f"\n检查文件: {filepath}")
    print("-" * 60)
    
    # 检查文件大小
    size = os.path.getsize(filepath)
    print(f"文件大小: {size:,} 字节 ({size/1024/1024:.2f} MB)")
    
    # 尝试读取文件
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            print(f"总行数: {len(lines)}")
            
            # 检查前几行
            for i, line in enumerate(lines[:3]):
                try:
                    data = json.loads(line)
                    prompt_len = len(data.get('prompt', ''))
                    max_tokens = data.get('max_tokens', 0)
                    
                    # 检查中文字符
                    chinese_chars = sum(1 for c in data['prompt'] if '\u4e00' <= c <= '\u9fff')
                    
                    print(f"\n第 {i+1} 行:")
                    print(f"  - Prompt 长度: {prompt_len} 字符")
                    print(f"  - 中文字符数: {chinese_chars}")
                    print(f"  - Max tokens: {max_tokens}")
                    print(f"  - Prompt 前50字符: {data['prompt'][:50]}")
                    
                    # 检查是否有乱码
                    if '�' in data['prompt']:
                        print(f"  ⚠ 警告: 发现乱码字符")
                    else:
                        print(f"  ✓ 编码正常")
                        
                except json.JSONDecodeError as e:
                    print(f"  ✗ JSON 解析错误: {e}")
                except Exception as e:
                    print(f"  ✗ 错误: {e}")
        
        print(f"\n✓ 文件检查完成")
        return True
        
    except UnicodeDecodeError as e:
        print(f"✗ 编码错误: {e}")
        print("  文件可能不是 UTF-8 编码")
        return False
    except Exception as e:
        print(f"✗ 读取错误: {e}")
        return False

def main():
    print("="*60)
    print("数据集诊断工具")
    print("="*60)
    
    # 查找所有数据集文件
    pattern = 'datasets/generated/token_based/*.jsonl'
    files = glob.glob(pattern)
    
    if not files:
        print(f"\n未找到数据集文件: {pattern}")
        print("请先运行: regenerate_dataset.bat")
        return
    
    print(f"\n找到 {len(files)} 个数据集文件")
    
    # 检查每个文件
    results = {}
    for filepath in sorted(files):
        results[filepath] = check_file(filepath)
    
    # 总结
    print("\n" + "="*60)
    print("诊断总结")
    print("="*60)
    
    for filepath, success in results.items():
        status = "✓ 正常" if success else "✗ 有问题"
        print(f"{status}: {os.path.basename(filepath)}")
    
    if all(results.values()):
        print("\n✓ 所有数据集文件正常")
    else:
        print("\n⚠ 部分数据集文件有问题，建议重新生成")
        print("运行: regenerate_dataset.bat")

if __name__ == '__main__':
    main()
