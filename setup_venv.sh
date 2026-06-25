#!/bin/bash
# 创建和激活虚拟环境的脚本

echo "创建虚拟环境..."
python3 -m venv venv

echo "激活虚拟环境..."
source venv/bin/activate

echo "安装项目依赖..."
pip install -q requests openpyxl pandas python-dotenv pytest

echo "虚拟环境已激活！"
echo "Python 版本: $(python --version)"
echo "Python 路径: $(which python)"

echo ""
echo "使用说明："
echo "1. 激活虚拟环境: source venv/bin/activate"
echo "2. 运行爬虫: python crawler.py"
echo "3. 运行测试: python test_run.py"
echo "4. 退出虚拟环境: deactivate"