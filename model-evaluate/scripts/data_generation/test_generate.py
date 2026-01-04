#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试数据生成脚本
"""
from questions_data import QUESTIONS
from padding_data import PADDING_TEXTS

print("=" * 60)
print("数据统计")
print("=" * 60)
print(f"问题总数: {len(QUESTIONS)}")
print(f"填充文本总数: {len(PADDING_TEXTS)}")
print()

print("前5个问题:")
for i, q in enumerate(QUESTIONS[:5], 1):
    print(f"  {i}. {q}")
print()

print("填充文本统计:")
for i, text in enumerate(PADDING_TEXTS[:5], 1):
    print(f"  {i}. 长度: {len(text)} 字符, ~{len(text)//1.5:.0f} tokens")
print()

print("=" * 60)
print("✓ 数据加载成功！")
print("=" * 60)
