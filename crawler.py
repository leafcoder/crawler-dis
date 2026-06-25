#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
OMIM 疾病数据爬虫

从 g-cat.bgidx.cn 平台批量获取 OMIM 疾病数据，包括疾病列表和疾病详情信息。
"""

import json
import logging
import os
import random
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
import requests
from dotenv import load_dotenv

from cba import cba_decode, cba_encode

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('crawler.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# API 接口地址
LIST_API_URL = "https://g-cat.bgidx.cn/phalapi/public/index.php?s=Jym.Jys.SearchOMIM"
INFO_API_URL = "https://g-cat.bgidx.cn/phalapi/public/index.php?s=Jym.Jys.GetDisInfo"

# 请求头
HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Encoding": "gzip, deflate, br, zstd",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Connection": "keep-alive",
    "Content-Type": "application/x-www-form-urlencoded",
    "Host": "g-cat.bgidx.cn",
    "Origin": "https://g-cat.bgidx.cn",
    "Referer": "https://g-cat.bgidx.cn/web/",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36",
    "sec-ch-ua": '"Google Chrome";v="149", "Chromium";v="149", "Not)A;Brand;v="24"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Linux"'
}

# 项目根目录
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "output"

# 数据更新周期（天）
DATA_UPDATE_CYCLE = 365  # 默认一年更新一次


class OMIMCrawler:
    """OMIM 疾病数据爬虫"""

    def __init__(self, username: str, password: str):
        """
        初始化爬虫

        Args:
            username: 已编码的用户名
            password: 已编码的密码
        """
        self.username = username
        self.password = password
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
        # 加载空数据 OMIM ID 记录
        self.empty_omim_ids = self.load_empty_omim_ids()

    def get_disease_list(self, omim_id: str, count: str = "1") -> Optional[Dict[str, Any]]:
        """
        查询疾病列表

        Args:
            omim_id: OMIM ID
            count: 返回数量，默认为 "1"

        Returns:
            解码后的疾病列表数据，失败返回 None
        """
        try:
            # 编码参数（用户名和密码已经编码，直接使用）
            encoded_username = self.username
            encoded_password = self.password
            encoded_omim_id = cba_encode(omim_id)
            encoded_count = cba_encode(count)

            data = {
                "a": encoded_username,
                "b": encoded_password,
                "c": encoded_omim_id,
                "d": encoded_count
            }

            logger.info(f"正在查询疾病列表: OMIM ID = {omim_id}")
            response = self.session.post(LIST_API_URL, data=data, timeout=30)
            response.raise_for_status()

            result = response.json()

            if result.get("ret") != 200:
                logger.error(f"API 返回错误: {result}")
                return None

            # 解码数据
            decoded_data = cba_decode(result["data"])
            logger.info(f"成功获取疾病列表: OMIM ID = {omim_id}")
            return decoded_data

        except requests.exceptions.RequestException as e:
            logger.error(f"网络请求失败: OMIM ID = {omim_id}, 错误: {e}")
            return None
        except Exception as e:
            logger.error(f"数据解码失败: OMIM ID = {omim_id}, 错误: {e}")
            return None

    def get_disease_info(self, disease_id: str) -> Optional[Dict[str, Any]]:
        """
        获取疾病详情

        Args:
            disease_id: 疾病 ID（从列表接口获取）

        Returns:
            解码后的疾病详情数据，失败返回 None
        """
        try:
            # 编码参数（用户名和密码已经编码，直接使用）
            encoded_username = self.username
            encoded_password = self.password
            encoded_disease_id = cba_encode(disease_id)

            data = {
                "a": encoded_username,
                "b": encoded_password,
                "c": encoded_disease_id
            }

            logger.info(f"正在获取疾病详情: Disease ID = {disease_id}")
            response = self.session.post(INFO_API_URL, data=data, timeout=30)
            response.raise_for_status()

            result = response.json()

            if result.get("ret") != 200:
                logger.error(f"API 返回错误: {result}")
                return None

            # 解码数据
            decoded_data = cba_decode(result["data"])
            logger.info(f"成功获取疾病详情: Disease ID = {disease_id}")
            return decoded_data

        except requests.exceptions.RequestException as e:
            logger.error(f"网络请求失败: Disease ID = {disease_id}, 错误: {e}")
            return None
        except Exception as e:
            logger.error(f"数据解码失败: Disease ID = {disease_id}, 错误: {e}")
            return None

    def save_json(self, data: Dict[str, Any], file_path: Path) -> bool:
        """
        保存 JSON 数据到文件

        Args:
            data: JSON 数据
            file_path: 文件路径

        Returns:
            成功返回 True，失败返回 False
        """
        try:
            file_path.parent.mkdir(parents=True, exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logger.info(f"数据已保存: {file_path}")
            return True
        except IOError as e:
            logger.error(f"文件写入失败: {file_path}, 错误: {e}")
            return False

    def load_json(self, file_path: Path) -> Optional[Dict[str, Any]]:
        """
        从文件加载 JSON 数据

        Args:
            file_path: 文件路径

        Returns:
            JSON 数据，失败返回 None
        """
        try:
            if not file_path.exists():
                return None
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"文件读取失败: {file_path}, 错误: {e}")
            return None

    def load_empty_omim_ids(self) -> Dict[str, str]:
        """
        加载空数据 OMIM ID 记录

        Returns:
            空数据 OMIM ID 字典，包含 OMIM ID 和记录时间
        """
        empty_file = OUTPUT_DIR / "empty_omim_ids.json"
        data = self.load_json(empty_file)
        if data:
            return data
        return {}

    def save_empty_omim_id(self, omim_id: str) -> bool:
        """
        保存空数据 OMIM ID 到记录文件

        Args:
            omim_id: OMIM ID

        Returns:
            成功返回 True，失败返回 False
        """
        from datetime import datetime

        # 记录当前时间
        self.empty_omim_ids[omim_id] = datetime.now().strftime("%Y-%m-%d")

        # 保存到文件
        empty_file = OUTPUT_DIR / "empty_omim_ids.json"
        return self.save_json(self.empty_omim_ids, empty_file)

    def should_skip_empty_omim_id(self, omim_id: str) -> bool:
        """
        检查是否应该跳过空数据 OMIM ID

        Args:
            omim_id: OMIM ID

        Returns:
            如果应该跳过返回 True，否则返回 False
        """
        from datetime import datetime

        if omim_id not in self.empty_omim_ids:
            return False

        # 检查记录时间是否超过更新周期
        record_time_str = self.empty_omim_ids[omim_id]
        try:
            record_time = datetime.strptime(record_time_str, "%Y-%m-%d")
            current_time = datetime.now()
            days_passed = (current_time - record_time).days

            if days_passed < DATA_UPDATE_CYCLE:
                logger.info(f"跳过空数据 OMIM ID: {omim_id} "
                            f"(上次检查: {record_time_str}, 已过 {days_passed} 天)")
                return True
        except Exception as e:
            logger.error(f"解析时间失败: {record_time_str}, 错误: {e}")

        return False

    def process_omim_id(self, omim_id: str) -> bool:
        """
        处理单个 OMIM ID

        Args:
            omim_id: OMIM ID

        Returns:
            成功返回 True，失败返回 False
        """
        # 检查是否已存在详情文件
        info_file = OUTPUT_DIR / "info" / f"{omim_id}_info.json"
        if info_file.exists():
            logger.info(f"跳过已存在的 OMIM ID: {omim_id}")
            return True

        # 检查是否应该跳过空数据 OMIM ID
        if self.should_skip_empty_omim_id(omim_id):
            return False

        # 查询疾病列表
        list_data = self.get_disease_list(omim_id)
        if not list_data or "list" not in list_data or not list_data["list"]:
            logger.warning(f"未找到疾病列表数据: OMIM ID = {omim_id}")
            # 记录空数据 OMIM ID
            self.save_empty_omim_id(omim_id)
            return False

        # 保存列表数据
        list_file = OUTPUT_DIR / "list" / f"{omim_id}_list.json"
        self.save_json(list_data, list_file)

        # 获取疾病 ID
        disease_id = list_data["list"][0].get("ID")
        if not disease_id:
            logger.warning(f"疾病列表缺少 ID 字段: OMIM ID = {omim_id}")
            return False

        # 随机延迟 1-3 秒
        time.sleep(random.uniform(1, 3))

        # 获取疾病详情
        info_data = self.get_disease_info(disease_id)
        if not info_data or "info" not in info_data:
            logger.warning(f"未找到疾病详情数据: OMIM ID = {omim_id}")
            return False

        # 保存详情数据
        self.save_json(info_data, info_file)

        return True

    def generate_excel(self, all_omim_ids: List[str]) -> bool:
        """
        生成 Excel 汇总文件，包含所有 OMIM ID（包括无法查询到数据的）

        Args:
            all_omim_ids: 所有 OMIM ID 列表

        Returns:
            成功返回 True，失败返回 False
        """
        logger.info("开始生成 Excel 汇总文件...")

        info_dir = OUTPUT_DIR / "info"

        # 收集所有疾病详情数据
        all_data = []

        # 处理每个 OMIM ID
        for omim_id in all_omim_ids:
            info_file = info_dir / f"{omim_id}_info.json"
            if info_file.exists():
                # 有数据的 OMIM ID
                data = self.load_json(info_file)
                if data and "info" in data:
                    info = data["info"]
                    all_data.append({
                        "OMIM": info.get("OMIM", ""),
                        "DiseaseNameCH": info.get("DiseaseNameCH", ""),
                        "DiseaseNameEN": info.get("DiseaseNameEN", ""),
                        "AliasEN": info.get("AliasEN", ""),
                        "DiseaseType": info.get("DiseaseType", ""),
                        "Gene": info.get("Gene", ""),
                        "Prevalence": info.get("Prevalence", ""),
                        "ModeInheritance": info.get("ModeInheritance", ""),
                        "AgeOnset": info.get("AgeOnset", ""),
                        "SystemSort": info.get("SystemSort", ""),
                        "GeneralizationCH": info.get("GeneralizationCH", ""),
                        "DataStatus": "有数据"
                    })
            else:
                # 无数据的 OMIM ID
                all_data.append({
                    "OMIM": omim_id,
                    "DiseaseNameCH": "",
                    "DiseaseNameEN": "",
                    "AliasEN": "",
                    "DiseaseType": "",
                    "Gene": "",
                    "Prevalence": "",
                    "ModeInheritance": "",
                    "AgeOnset": "",
                    "SystemSort": "",
                    "GeneralizationCH": "",
                    "DataStatus": "无数据"
                })

        if not all_data:
            logger.warning("没有找到任何数据")
            return False

        # 创建 DataFrame 并保存为 Excel
        df = pd.DataFrame(all_data)
        excel_file = OUTPUT_DIR / "excel" / "all_disease_info.xlsx"
        excel_file.parent.mkdir(parents=True, exist_ok=True)

        try:
            df.to_excel(excel_file, index=False, engine='openpyxl')
            logger.info(f"Excel 文件已生成: {excel_file}")
            logger.info(f"共包含 {len(all_data)} 条数据 "
                        f"(有数据: {len([d for d in all_data if d['DataStatus'] == '有数据'])}, "
                        f"无数据: {len([d for d in all_data if d['DataStatus'] == '无数据'])})")
            return True
        except Exception as e:
            logger.error(f"Excel 文件生成失败: {e}")
            return False


def load_omim_ids(file_path: Path) -> List[str]:
    """
    从 Excel 文件加载 OMIM ID 列表

    Args:
        file_path: Excel 文件路径

    Returns:
        OMIM ID 列表
    """
    try:
        df = pd.read_excel(file_path)
        omim_ids = df["# MIM Number"].astype(str).tolist()
        # 去重并过滤无效值
        omim_ids = list(set([str(int(float(oid))) for oid in omim_ids if pd.notna(oid)]))
        logger.info(f"从 {file_path} 加载了 {len(omim_ids)} 个 OMIM ID")
        return omim_ids
    except Exception as e:
        logger.error(f"加载 OMIM ID 失败: {e}")
        return []


def main():
    """主函数"""
    # 加载环境变量
    load_dotenv()

    # 从环境变量获取用户名和密码
    username = os.getenv("USERNAME")
    password = os.getenv("PASSWORD")

    if not username or not password:
        logger.error("未找到用户名或密码，请检查 .env 文件")
        return

    # 加载 OMIM ID 列表
    omim_file = DATA_DIR / "OMIM表型编号.xlsx"
    if not omim_file.exists():
        logger.error(f"数据源文件不存在: {omim_file}")
        return

    omim_ids = load_omim_ids(omim_file)
    if not omim_ids:
        logger.error("OMIM ID 列表为空")
        return

    # 创建爬虫实例
    crawler = OMIMCrawler(username, password)

    # 统计信息
    total = len(omim_ids)
    success = 0
    failed = 0

    logger.info(f"开始处理 {total} 个 OMIM ID...")

    # 处理每个 OMIM ID
    for i, omim_id in enumerate(omim_ids, 1):
        logger.info(f"进度: {i}/{total}")
        if crawler.process_omim_id(omim_id):
            success += 1
        else:
            failed += 1

        # 每处理 10 个 ID 随机延迟一下
        if i % 10 == 0:
            time.sleep(random.uniform(2, 5))

    # 生成 Excel 汇总文件（包含所有 OMIM ID）
    crawler.generate_excel(omim_ids)

    # 输出统计信息
    logger.info(f"处理完成！总计: {total}, 成功: {success}, 失败: {failed}")
    logger.info(f"空数据 OMIM ID 已记录到: {OUTPUT_DIR / 'empty_omim_ids.json'}")


if __name__ == "__main__":
    main()
