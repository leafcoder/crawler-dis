#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
OMIM 爬虫单元测试
"""

import json
import os
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from cba import cba_decode, cba_encode
from crawler import OMIMCrawler, load_omim_ids


class TestCBA:
    """测试编码解码功能"""

    def test_encode_decode_string(self):
        """测试字符串的编码和解码"""
        original = "test_string"
        encoded = cba_encode(original)
        decoded = cba_decode(encoded)
        assert decoded == original

    def test_encode_decode_dict(self):
        """测试字典的编码和解码"""
        original = {"key": "value", "number": 123}
        encoded = cba_encode(original)
        decoded = cba_decode(encoded)
        assert decoded == original

    def test_encode_decode_list(self):
        """测试列表的编码和解码"""
        original = [1, 2, 3, "test"]
        encoded = cba_encode(original)
        decoded = cba_decode(encoded)
        assert decoded == original

    def test_encode_decode_chinese(self):
        """测试中文字符串的编码和解码"""
        original = "马凡综合征"
        encoded = cba_encode(original)
        decoded = cba_decode(encoded)
        assert decoded == original


class TestOMIMCrawler:
    """测试 OMIMCrawler 类"""

    @pytest.fixture
    def crawler(self):
        """创建爬虫实例"""
        return OMIMCrawler("test_username", "test_password")

    @pytest.fixture
    def temp_dir(self):
        """创建临时目录"""
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        # 清理临时目录
        import shutil
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)

    def test_init(self, crawler):
        """测试初始化"""
        assert crawler.username == "test_username"
        assert crawler.password == "test_password"
        assert crawler.session is not None

    def test_save_json(self, crawler, temp_dir):
        """测试保存 JSON 文件"""
        data = {"test": "data", "number": 123}
        file_path = Path(temp_dir) / "test.json"

        result = crawler.save_json(data, file_path)

        assert result is True
        assert file_path.exists()

        with open(file_path, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        assert loaded_data == data

    def test_load_json(self, crawler, temp_dir):
        """测试加载 JSON 文件"""
        data = {"test": "data", "number": 123}
        file_path = Path(temp_dir) / "test.json"

        # 先保存文件
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        # 加载文件
        loaded_data = crawler.load_json(file_path)
        assert loaded_data == data

    def test_load_json_not_exists(self, crawler, temp_dir):
        """测试加载不存在的 JSON 文件"""
        file_path = Path(temp_dir) / "not_exists.json"
        result = crawler.load_json(file_path)
        assert result is None

    @patch('crawler.cba_encode')
    @patch('crawler.requests.Session.post')
    def test_get_disease_list_success(self, mock_post, mock_encode, crawler):
        """测试成功获取疾病列表"""
        # 模拟编码函数
        mock_encode.return_value = "encoded_value"

        # 模拟 API 响应
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "ret": 200,
            "data": "encoded_data"
        }
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        # 模拟解码函数
        with patch('crawler.cba_decode') as mock_decode:
            mock_decode.return_value = {
                "list": [
                    {
                        "ID": "354",
                        "OMIM": "154700",
                        "DiseaseNameCH": "马凡综合征"
                    }
                ]
            }

            result = crawler.get_disease_list("154700")

            assert result is not None
            assert "list" in result
            assert result["list"][0]["ID"] == "354"

    @patch('crawler.cba_encode')
    @patch('crawler.requests.Session.post')
    def test_get_disease_info_success(self, mock_post, mock_encode, crawler):
        """测试成功获取疾病详情"""
        # 模拟编码函数
        mock_encode.return_value = "encoded_value"

        # 模拟 API 响应
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "ret": 200,
            "data": "encoded_data"
        }
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        # 模拟解码函数
        with patch('crawler.cba_decode') as mock_decode:
            mock_decode.return_value = {
                "info": {
                    "OMIM": "154700",
                    "DiseaseNameCH": "马凡综合征",
                    "Gene": "FBN1"
                }
            }

            result = crawler.get_disease_info("354")

            assert result is not None
            assert "info" in result
            assert result["info"]["OMIM"] == "154700"

    @patch('crawler.time.sleep')
    @patch('crawler.OMIMCrawler.get_disease_info')
    @patch('crawler.OMIMCrawler.get_disease_list')
    def test_process_omim_id_success(self, mock_get_list, mock_get_info, mock_sleep, crawler, temp_dir):
        """测试成功处理 OMIM ID"""
        # 设置输出目录
        import crawler as crawler_module
        original_output = crawler_module.OUTPUT_DIR
        crawler_module.OUTPUT_DIR = Path(temp_dir)

        try:
            # 模拟数据
            mock_get_list.return_value = {
                "list": [
                    {
                        "ID": "354",
                        "OMIM": "154700",
                        "DiseaseNameCH": "马凡综合征"
                    }
                ]
            }

            mock_get_info.return_value = {
                "info": {
                    "OMIM": "154700",
                    "DiseaseNameCH": "马凡综合征",
                    "Gene": "FBN1"
                }
            }

            # 处理 OMIM ID（使用 crawler 实例而不是模块）
            result = crawler.process_omim_id("154700")

            assert result is True
            mock_get_list.assert_called_once_with("154700")
            mock_get_info.assert_called_once_with("354")

            # 验证文件是否创建
            list_file = Path(temp_dir) / "list" / "154700_list.json"
            info_file = Path(temp_dir) / "info" / "154700_info.json"
            assert list_file.exists()
            assert info_file.exists()
        finally:
            crawler_module.OUTPUT_DIR = original_output


class TestLoadOMIMIds:
    """测试加载 OMIM ID 功能"""

    def test_load_omim_ids_success(self):
        """测试成功加载 OMIM ID"""
        # 创建临时 Excel 文件
        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as tmp:
            tmp_path = Path(tmp.name)

        try:
            # 创建测试数据
            df = pd.DataFrame({
                '# MIM Number': [154700, 100070, 100100],
                'Other Column': ['A', 'B', 'C']
            })
            df.to_excel(tmp_path, index=False)

            # 加载 OMIM ID
            omim_ids = load_omim_ids(tmp_path)

            assert len(omim_ids) == 3
            assert '154700' in omim_ids
            assert '100070' in omim_ids
            assert '100100' in omim_ids
        finally:
            if tmp_path.exists():
                tmp_path.unlink()

    def test_load_omim_ids_with_duplicates(self):
        """测试加载包含重复 OMIM ID 的文件"""
        # 创建临时 Excel 文件
        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as tmp:
            tmp_path = Path(tmp.name)

        try:
            # 创建测试数据（包含重复）
            df = pd.DataFrame({
                '# MIM Number': [154700, 154700, 100070],
                'Other Column': ['A', 'B', 'C']
            })
            df.to_excel(tmp_path, index=False)

            # 加载 OMIM ID（应该去重）
            omim_ids = load_omim_ids(tmp_path)

            assert len(omim_ids) == 2
            assert '154700' in omim_ids
            assert '100070' in omim_ids
        finally:
            if tmp_path.exists():
                tmp_path.unlink()


class TestIntegration:
    """集成测试：测试真实的 API 调用"""

    @pytest.fixture
    def real_crawler(self):
        """使用真实凭证创建爬虫实例"""
        from dotenv import load_dotenv
        load_dotenv()

        username = os.getenv("USERNAME")
        password = os.getenv("PASSWORD")

        if not username or not password:
            pytest.skip("未找到真实凭证，跳过集成测试")

        return OMIMCrawler(username, password)

    def test_real_api_call_154700(self, real_crawler):
        """测试真实 API 调用：马凡综合征 (OMIM ID: 154700)"""
        # 测试获取疾病列表
        list_data = real_crawler.get_disease_list("154700")

        assert list_data is not None, "获取疾病列表失败"

        # 检查返回数据状态
        if list_data.get("status") == -1:
            pytest.skip("API 返回 status=-1，可能认证失败或数据不存在")

        assert "list" in list_data, "返回数据缺少 list 字段"
        assert len(list_data["list"]) > 0, "疾病列表为空"

        disease = list_data["list"][0]
        assert "ID" in disease, "疾病数据缺少 ID 字段"
        assert "OMIM" in disease, "疾病数据缺少 OMIM 字段"
        assert disease["OMIM"] == "154700", "OMIM ID 不匹配"

        # 获取疾病 ID
        disease_id = disease["ID"]

        # 测试获取疾病详情
        import time
        import random
        time.sleep(random.uniform(1, 3))  # 延迟避免请求过快

        info_data = real_crawler.get_disease_info(disease_id)

        assert info_data is not None, "获取疾病详情失败"

        # 检查返回数据状态
        if info_data.get("status") == -1:
            pytest.skip("API 返回 status=-1，可能认证失败或数据不存在")

        assert "info" in info_data, "返回数据缺少 info 字段"

        info = info_data["info"]
        assert "OMIM" in info, "疾病详情缺少 OMIM 字段"
        assert "DiseaseNameCH" in info, "疾病详情缺少 DiseaseNameCH 字段"
        assert "Gene" in info, "疾病详情缺少 Gene 字段"

        # 验证关键字段
        assert info["OMIM"] == "154700", "疾病详情 OMIM ID 不匹配"
        print(f"\n疾病名称: {info.get('DiseaseNameCH')}")
        print(f"基因: {info.get('Gene')}")
        print(f"遗传模式: {info.get('ModeInheritance')}")

    def test_real_api_call_100070(self, real_crawler):
        """测试真实 API 调用：OMIM ID: 100070"""
        # 测试获取疾病列表
        list_data = real_crawler.get_disease_list("100070")

        assert list_data is not None, "获取疾病列表失败"

        # 检查返回数据状态
        if list_data.get("status") == -1:
            pytest.skip("API 返回 status=-1，可能认证失败或数据不存在")

        assert "list" in list_data, "返回数据缺少 list 字段"

        # 注意：某些 OMIM ID 可能没有对应的疾病数据
        if len(list_data["list"]) > 0:
            disease = list_data["list"][0]
            assert "ID" in disease, "疾病数据缺少 ID 字段"
            assert "OMIM" in disease, "疾病数据缺少 OMIM 字段"

            # 获取疾病 ID
            disease_id = disease["ID"]

            # 测试获取疾病详情
            import time
            import random
            time.sleep(random.uniform(1, 3))  # 延迟避免请求过快

            info_data = real_crawler.get_disease_info(disease_id)

            assert info_data is not None, "获取疾病详情失败"

            # 检查返回数据状态
            if info_data.get("status") == -1:
                pytest.skip("API 返回 status=-1，可能认证失败或数据不存在")

            assert "info" in info_data, "返回数据缺少 info 字段"

            info = info_data["info"]
            assert "OMIM" in info, "疾病详情缺少 OMIM 字段"
            print(f"\nOMIM ID: {info.get('OMIM')}")
            print(f"疾病名称: {info.get('DiseaseNameCH')}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
