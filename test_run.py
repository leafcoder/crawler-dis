#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试爬虫脚本 - 只处理前 10 个 OMIM ID
"""

import os
from pathlib import Path

from dotenv import load_dotenv

from crawler import OMIMCrawler, load_omim_ids

# 加载环境变量
load_dotenv()

# 从环境变量获取用户名和密码
username = os.getenv("USERNAME")
password = os.getenv("PASSWORD")

if not username or not password:
    print("未找到用户名或密码，请检查 .env 文件")
    exit(1)

# 加载 OMIM ID 列表
omim_file = Path(__file__).parent / "data" / "OMIM表型编号.xlsx"
omim_ids = load_omim_ids(omim_file)

# 只取前 10 个 OMIM ID 进行测试
test_ids = omim_ids[:10]

print(f"测试 OMIM ID: {test_ids}")

# 创建爬虫实例
crawler = OMIMCrawler(username, password)

# 统计信息
total = len(test_ids)
success = 0
failed = 0

# 处理每个 OMIM ID
for i, omim_id in enumerate(test_ids, 1):
    print(f"\n进度: {i}/{total}")
    if crawler.process_omim_id(omim_id):
        success += 1
    else:
        failed += 1

# 生成 Excel 汇总文件（包含所有测试的 OMIM ID）
crawler.generate_excel(test_ids)

# 输出统计信息
print(f"\n处理完成！总计: {total}, 成功: {success}, 失败: {failed}")