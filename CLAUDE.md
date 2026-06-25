# 疾病爬虫

## 项目概述

本项目用于从 g-cat.bgidx.cn 平台批量获取 OMIM 疾病数据，包括疾病列表和疾病详情信息。数据通过 API 接口获取，经过编码/解码处理后保存为 JSON 文件，最终汇总导出为 Excel 文件。

## 目录

- [环境依赖](#环境依赖)
- [项目结构](#项目结构)
- [快速开始](#快速开始)
- [OMIM ID 来源](#omim-id-来源)
- [API 接口说明](#api-接口说明)
- [数据保存规则](#数据保存规则)
- [编码解码工具](#编码解码工具)
- [注意事项](#注意事项)
- [错误处理](#错误处理)
- [日志记录](#日志记录)

## 环境依赖

### Python 版本

- Python >= 3.7

### 必需的 Python 包

```bash
pip install requests openpyxl pandas python-dotenv pytest
```

### 项目依赖说明

- `requests`: HTTP 请求库，用于调用 API 接口
- `openpyxl`: Excel 文件读写库，用于生成最终的汇总文件
- `pandas`: 数据处理库，用于数据转换和 Excel 导出
- `python-dotenv`: 环境变量加载库，用于从 .env 文件加载配置
- `pytest`: 测试框架，用于运行单元测试
- `base64`: 标准库，用于 Base64 编解码
- `json`: 标准库，用于 JSON 数据处理

### 虚拟环境设置

#### 1. 安装 python3-venv（如果需要）

**Debian/Ubuntu 系统:**
```bash
sudo apt install python3.12-venv
```

**其他系统:**
如果您的系统缺少 python3-venv 包，请先安装它。

#### 2. 创建虚拟环境

```bash
# 创建虚拟环境
python3 -m venv venv
```

#### 3. 激活虚拟环境

**Linux/macOS:**
```bash
source venv/bin/activate
```

**Windows:**
```bash
# PowerShell
venv\Scripts\Activate.ps1

# CMD
venv\Scripts\activate.bat
```

#### 4. 安装依赖

```bash
# 激活虚拟环境后安装依赖
pip install requests openpyxl pandas python-dotenv pytest
```

#### 5. 验证安装

```bash
# 检查 Python 版本
python --version

# 检查已安装的包
pip list
```

#### 6. 退出虚拟环境

```bash
deactivate
```

#### 7. 使用脚本快速设置

```bash
# 运行设置脚本（自动创建虚拟环境并安装依赖）
chmod +x setup_venv.sh
./setup_venv.sh
```

#### 8. 使用系统 Python（如果无法创建虚拟环境）

如果您的系统无法创建虚拟环境，可以直接使用系统 Python 并安装依赖：

```bash
# 安装依赖（使用 --break-system-packages 标志）
pip install requests openpyxl pandas python-dotenv pytest --break-system-packages
```

## 项目结构

```
crawl-dis/
├── cba.py                    # 编码/解码工具模块
├── crawler.py                # 主爬虫程序
├── test_crawler.py           # 单元测试文件
├── test_run.py               # 测试运行脚本（小规模测试）
├── .gitignore                # Git 忽略文件配置
├── data/
│   └── OMIM表型编号.xlsx     # OMIM ID 数据源
├── output/                   # 输出目录（不提交到 Git）
│   ├── list/                 # 疾病列表数据存储目录
│   │   └── <OMIM_ID>_list.json
│   ├── info/                 # 疾病详情数据存储目录
│   │   └── <OMIM_ID>_info.json
│   ├── excel/                # Excel 汇总文件存储目录
│   │   └── all_disease_info.xlsx
│   └── empty_omim_ids.json   # 空数据 OMIM ID 记录文件
├── .env                      # 环境变量配置文件（不提交到 Git）
├── crawler.log               # 爬虫运行日志（不提交到 Git）
└── CLAUDE.md                 # 本文档
```

## 快速开始

### 1. 准备数据源

确保 `data/OMIM表型编号.xlsx` 文件存在，且包含 `# MIM Number` 列。

### 2. 配置用户凭证

在代码中配置正确的用户名和密码（需要通过 `cba_encode` 函数编码）。通过 .env 文件获取用户名和密码，用户名和密码已编码。

### 3. 运行爬虫

```bash
python crawler.py
```

### 4. 查看结果

- JSON 数据：`output/list/` 和 `output/info/` 目录
- Excel 汇总：`output/excel/all_disease_info.xlsx`

## OMIM ID 来源

从文件 `data/OMIM表型编号.xlsx` 中读取 OMIM ID 列表，数据位于 `# MIM Number` 列。

**注意事项：**

- 文件必须存在且格式正确
- OMIM ID 应为有效的数字编号
- 建议在处理前进行数据去重和格式验证

## API 接口说明

### 1. 查询疾病列表接口

**接口地址：**

```
POST https://g-cat.bgidx.cn/phalapi/public/index.php?s=Jym.Jys.SearchOMIM
```

**请求参数：**

| 参数 | 类型   | 说明                          | 是否必需 | 编码要求       |
| ---- | ------ | ----------------------------- | -------- | -------------- |
| a    | string | 用户名                        | 是       | 需通过 cba 编码 |
| b    | string | 密码                          | 是       | 需通过 cba 编码 |
| c    | string | OMIM ID                       | 是       | 需通过 cba 编码 |
| d    | string | 返回数量，默认为 "1"          | 是       | 需通过 cba 编码 |

**请求示例：**

```python
import requests
from cba import cba_encode

# 编码参数
encoded_username = cba_encode("your_username")
encoded_password = cba_encode("your_password")
encoded_omim_id = cba_encode("154700")
encoded_count = cba_encode("1")

# 发送请求
data = {
    "a": encoded_username,
    "b": encoded_password,
    "c": encoded_omim_id,
    "d": encoded_count
}

response = requests.post(url, data=data, headers=headers)
result = response.json()
```

**返回结果示例：**

```json
{
    "ret": 200,
    "data": "编码后的数据字符串",
    "msg": ""
}
```

**数据解码：**

```python
from cba import cba_decode

# 解码 data 字段
decoded_data = cba_decode(result["data"])
# decoded_data 格式：
# {
#     "list": [
#         {
#             "ID": "354",
#             "OMIM": "154700",
#             "DiseaseNameCH": "马凡综合征",
#             "GeneralizationCH": "疾病简介...",
#             "DiseaseNameEN": "Marfan Syndrome; MFS",
#             "AliasEN_check": ";MFS;Marfan Syndrome, Type I;MFS1;"
#         }
#     ],
#     "count": 1,
#     "status": 0
# }
```

**关键字段说明：**

- `ID`: 疾病 ID，用于后续获取疾病详情
- `OMIM`: OMIM 编号
- `DiseaseNameCH`: 疾病中文名称
- `DiseaseNameEN`: 疾病英文名称
- `GeneralizationCH`: 疾病简介
- `AliasEN_check`: 英文别名

### 2. 获取疾病详情接口

**接口地址：**

```
POST https://g-cat.bgidx.cn/phalapi/public/index.php?s=Jym.Jys.GetDisInfo
```

**请求参数：**

| 参数 | 类型   | 说明              | 是否必需 | 编码要求       |
| ---- | ------ | ----------------- | -------- | -------------- |
| a    | string | 用户名            | 是       | 需通过 cba 编码 |
| b    | string | 密码              | 是       | 需通过 cba 编码 |
| c    | string | 疾病 ID           | 是       | 需通过 cba 编码 |

**请求示例：**

```python
# 编码参数
encoded_username = cba_encode("your_username")
encoded_password = cba_encode("your_password")
encoded_disease_id = cba_encode("354")  # 从列表接口获取的 ID

# 发送请求
data = {
    "a": encoded_username,
    "b": encoded_password,
    "c": encoded_disease_id
}

response = requests.post(url, data=data, headers=headers)
result = response.json()
```

**返回结果示例：**

```json
{
    "ret": 200,
    "data": "编码后的数据字符串",
    "msg": ""
}
```

**数据解码：**

```python
from cba import cba_decode

# 解码 data 字段
decoded_data = cba_decode(result["data"])
# decoded_data 格式见下方示例
```

**疾病详情数据结构：**

```json
{
    "status": 0,
    "info": {
        "OMIM": "154700",
        "DiseaseNameCH": "马凡综合征",
        "DiseaseNameEN": "Marfan Syndrome",
        "AliasEN": "MFS; Marfan Syndrome, Type I; MFS1",
        "DiseaseType": "单基因病",
        "Gene": "FBN1",
        "Cytoband": "-",
        "Prevalence": "1/5,000-1/10,000",
        "ModeInheritance": "AD",
        "AgeOnset": "全年龄段",
        "GeneralizationCH": "疾病详细描述...",
        "SystemSort": "循环系统疾病",
        "pic": [
            {
                "picName": "154700-1.jpg",
                "Description": "马凡综合征",
                "ComeFrom": "图片来源"
            }
        ],
        "product": [
            {
                "id": "23",
                "productID": "DX0123",
                "productName": "马凡综合征",
                "disIntro": "检测介绍...",
                "gene": "ACTA2, CBS, COL3A1...",
                "method": "目标区捕获高通量测序",
                "scene": "① 临床辅助诊断\n② 已确诊家庭成员突变携带者筛查\n③ PGD/产前诊断",
                "request": "样本要求...",
                "period": "16个工作日",
                "ifGeneMore": true
            }
        ]
    }
}
```

**关键字段说明：**

- `OMIM`: OMIM 编号
- `DiseaseNameCH`: 疾病中文名称
- `DiseaseNameEN`: 疾病英文名称
- `AliasEN`: 英文别名
- `DiseaseType`: 疾病类型
- `Gene`: 相关基因
- `Cytoband`: 细胞带位置
- `Prevalence`: 患病率
- `ModeInheritance`: 遗传模式
- `AgeOnset`: 发病年龄
- `GeneralizationCH`: 疾病详细描述
- `SystemSort`: 系统分类
- `pic`: 图片信息列表
- `product`: 相关产品信息列表

## 数据保存规则

### 1. JSON 文件存储

#### 疾病列表数据

- **文件路径**: `output/list/<OMIM_ID>_list.json`
- **文件名示例**: `154700_list.json`
- **数据格式**: 解码后的疾病列表 JSON 数据

#### 疾病详情数据

- **文件路径**: `output/info/<OMIM_ID>_info.json`
- **文件名示例**: `154700_info.json`
- **数据格式**: 解码后的疾病详情 JSON 数据

### 2. Excel 汇总文件

- **文件路径**: `output/excel/all_disease_info.xlsx`
- **数据来源**: 所有疾病详情 JSON 文件
- **表格格式**:

| OMIM    | DiseaseNameCH | DiseaseNameEN    | AliasEN                                  | DiseaseType | Gene  | Prevalence        | ModeInheritance | AgeOnset | SystemSort    | GeneralizationCH                                                                                     | DataStatus |
| ------- | ------------- | ---------------- | ---------------------------------------- | ----------- | ----- | ----------------- | --------------- | -------- | ------------- | ---------------------------------------------------------------------------------------------------- | ---------- |
| 154700  | 马凡综合征    | Marfan Syndrome  | MFS; Marfan Syndrome, Type I; MFS1       | 单基因病    | FBN1  | 1/5,000-1/10,000  | AD              | 全年龄段 | 循环系统疾病  | 马凡综合征是一种结缔组织系统性疾病，其临床表现为心血管、肌肉骨骼、眼睛和肺各部位症状的可变组合... | 有数据     |
| 142335  |               |                  |                                          |             |       |                   |                 |          |               |                                                                                                      | 无数据     |

**字段映射说明：**

- Excel 表头直接对应疾病详情 JSON 中的字段名
- 所有字段均为文本格式
- 空值字段保存为空字符串
- `DataStatus` 字段为新增字段，用于标识数据状态：
  - "有数据": 表示该 OMIM ID 成功获取到疾病数据
  - "无数据": 表示该 OMIM ID 无法查询到疾病数据

## 编码解码工具

### cba.py 模块说明

`cba.py` 提供了两个核心函数用于数据的编码和解码。

#### cba_encode(data) - 编码函数

**功能：** 将 JSON 对象编码为特殊处理的 Base64 字符串

**参数：**
- `data`: 需要编码的 JSON 对象（字典、列表等）

**返回值：**
- 编码后的字符串

**使用示例：**

```python
from cba import cba_encode

# 编码用户名
encoded_username = cba_encode("your_username")

# 编码密码
encoded_password = cba_encode("your_password")

# 编码 OMIM ID
encoded_omim_id = cba_encode("154700")

# 编码返回数量
encoded_count = cba_encode("1")
```

#### cba(in_str) - 解码函数

**功能：** 解码经过特殊处理的 Base64 字符串

**参数：**
- `in_str`: 输入的编码字符串

**返回值：**
- 解析后的 JSON 对象

**使用示例：**

```python
from cba import cba_decode

# 解码 API 返回的 data 字段
encoded_data = "x1NzRlM1x1ODE5Y1x1NTQ4Y..."
decoded_data = cba_decode(encoded_data)

# decoded_data 为解析后的 JSON 对象
print(decoded_data["list"][0]["ID"])
```

## 注意事项

### 1. 请求头设置

请求接口时，必须设置模拟浏览器的请求头：

```python
headers = {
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
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36",
    "sec-ch-ua": '"Google Chrome";v="149", "Chromium";v="149", "Not)A;Brand";v="24"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Linux"'
}
```

### 2. 请求频率控制

- 每次请求疾病详情后，需要等待 **1-3 秒**
- 避免对服务器造成过大压力
- 建议使用 `time.sleep(random.uniform(1, 3))` 实现随机延迟

### 3. 数据缓存策略

- 请求成功后，立即保存到 JSON 文件
- 后续操作优先从 JSON 文件读取数据
- 避免重复请求相同的 OMIM ID

### 4. 去重处理

- 在请求前检查 `output/info/` 目录是否已存在对应的 JSON 文件
- 如果文件已存在，跳过该 OMIM ID 的请求
- 实现断点续爬功能

### 5. 数据验证

- 验证 API 返回的 `ret` 字段是否为 200
- 验证解码后的数据是否包含必需字段
- 记录异常数据以便后续排查

### 6. 空数据 OMIM ID 记录

为了避免重复请求空数据的接口，系统会自动记录查询结果为空的 OMIM ID：

- **记录文件**: `output/empty_omim_ids.json`
- **记录内容**: OMIM ID 和记录时间（格式：YYYY-MM-DD）
- **更新周期**: 默认为 365 天（可通过 `DATA_UPDATE_CYCLE` 常量修改）
- **跳过逻辑**: 在未到设定的数据更新时间前，系统会自动跳过这些 OMIM ID 的请求
- **日志记录**: 跳过时会记录上次检查时间和已过天数

**示例记录文件内容**:

```json
{
    "142335": "2026-06-25",
    "615649": "2026-06-25",
    "606972": "2026-06-25"
}
```

### 7. Excel 文件包含无数据 OMIM ID

最终的 Excel 汇总文件会包含所有 OMIM ID，包括无法查询到数据的 OMIM ID：

- **有数据 OMIM ID**: 包含完整的疾病信息，`DataStatus` 字段为 "有数据"
- **无数据 OMIM ID**: 其他字段为空，`DataStatus` 字段为 "无数据"
- **统计信息**: Excel 生成时会统计有数据和无数据的 OMIM ID 数量

**Excel 文件新增字段**:

| 字段名 | 说明 | 示例值 |
|--------|------|--------|
| DataStatus | 数据状态标识 | "有数据" 或 "无数据" |

## 错误处理

### 常见错误类型

#### 1. 网络请求错误

```python
try:
    response = requests.post(url, data=data, headers=headers, timeout=30)
    response.raise_for_status()
except requests.exceptions.RequestException as e:
    print(f"网络请求失败: {e}")
    # 重试或记录错误
```

#### 2. 数据解码错误

```python
try:
    decoded_data = cba(result["data"])
except Exception as e:
    print(f"数据解码失败: {e}")
    # 记录原始数据以便排查
```

#### 3. JSON 解析错误

```python
try:
    result = response.json()
except json.JSONDecodeError as e:
    print(f"JSON 解析失败: {e}")
    # 记录响应内容
```

#### 4. 文件写入错误

```python
try:
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
except IOError as e:
    print(f"文件写入失败: {e}")
    # 检查目录权限
```

### 错误日志记录

建议记录以下信息：

- 错误时间
- OMIM ID
- 错误类型
- 错误详情
- 原始响应数据（如果有）

## 日志记录

### 日志级别

- **INFO**: 正常流程日志（开始处理、完成处理等）
- **WARNING**: 警告信息（数据缺失、格式异常等）
- **ERROR**: 错误信息（请求失败、解码失败等）

### 日志示例

```python
import logging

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

# 记录日志
logger.info(f"开始处理 OMIM ID: {omim_id}")
logger.warning(f"疾病详情缺少字段: {omim_id}")
logger.error(f"请求失败: {omim_id}, 错误: {e}")
```

### 建议记录的信息

1. **开始处理**: 记录开始处理的 OMIM ID
2. **请求成功**: 记录成功获取的数据 ID
3. **数据保存**: 记录保存的文件路径
4. **跳过处理**: 记录已存在的文件跳过信息
5. **错误信息**: 记录所有错误和异常信息
6. **完成统计**: 记录处理总数、成功数、失败数

## 性能优化建议

### 1. 并发控制

- 使用线程池或协程提高并发性能
- 控制并发数量，避免对服务器造成压力
- 建议并发数不超过 2 个线程

### 2. 断点续爬

- 记录已处理的 OMIM ID 列表
- 程序中断后可从上次位置继续
- 定期保存进度信息

### 3. 数据压缩

- JSON 文件可考虑使用 gzip 压缩
- 减少磁盘空间占用

### 4. 增量更新

- 支持增量更新已有数据
- 只处理新增或变更的 OMIM ID

## 数据质量检查

### 1. 完整性检查

- 检查必需字段是否存在
- 检查字段值是否为空
- 统计缺失字段比例

### 2. 格式验证

- 验证 OMIM ID 格式（应为数字）
- 验证基因名称格式
- 验证患病率格式

### 3. 数据清洗

- 去除多余空格
- 统一格式（如基因名称大小写）
- 处理特殊字符

## 安全注意事项

### 1. 敏感信息保护

- 用户名和密码不要硬编码在代码中
- 使用环境变量或配置文件存储凭证
- 不要将凭证提交到版本控制系统

### 2. 数据安全

- 遵守数据使用协议
- 不要泄露敏感数据
- 定期清理临时文件

### 3. 网络安全

- 使用 HTTPS 协议
- 验证服务器证书
- 防止中间人攻击

## Git 使用注意事项

### 1. .gitignore 配置

项目已配置 `.gitignore` 文件，以下文件和目录不会提交到 Git：

- **output/**: 所有爬取的数据文件（JSON、Excel）
- **.env**: 环境变量配置文件（包含敏感信息）
- **crawler.log**: 爬虫运行日志文件
- **__pycache__/**: Python 缓存目录
- **.pytest_cache/**: pytest 缓存目录
- **venv/**: 虚拟环境目录

### 2. 提交到 Git 的文件

以下文件应该提交到 Git：

- **cba.py**: 编码解码工具模块
- **crawler.py**: 主爬虫程序
- **test_crawler.py**: 单元测试文件
- **test_run.py**: 测试运行脚本
- **CLAUDE.md**: 项目文档
- **.gitignore**: Git 忽略文件配置
- **data/OMIM表型编号.xlsx**: OMIM ID 数据源（如果是公开数据）

### 3. 初始化 Git 仓库

```bash
# 初始化 Git 仓库
git init

# 添加所有文件
git add .

# 创建首次提交
git commit -m "初始提交：实现 OMIM 疾病数据爬虫"

# 添加远程仓库
git remote add origin <your-repository-url>

# 推送到远程仓库
git push -u origin master
```

### 4. 注意事项

- **不要提交 .env 文件**: 包含用户名和密码等敏感信息
- **不要提交 output/ 目录**: 包含大量爬取的数据文件
- **不要提交日志文件**: 运行日志不应提交到版本控制
- **定期清理**: 定期清理 output/ 目录中的临时文件

## 常见问题

### Q1: 为什么需要编码参数？

A: 接口要求所有参数必须经过特殊的 Base64 编码处理，这是接口的安全机制。

### Q2: 如何获取用户名和密码？

A: 需要在 g-cat.bgidx.cn 平台注册账号获取，目前已经完成注册，从 `.env` 文件中获取用户名和密码。

### Q3: 数据更新频率是多少？

A: 根据实际需求确定，建议定期检查平台是否有数据更新，按照年度更新一次。

### Q4: 如何处理请求失败的情况？

A: 建议实现重试机制，记录失败信息，后续可手动补充。

### Q5: Excel 文件字段顺序是否固定？

A: 是的，Excel 文件的列顺序必须按照文档中表格的顺序排列。

## 单元测试

### 测试文件

项目包含完整的单元测试文件 `test_crawler.py`，用于验证爬虫功能的正确性。

### 测试内容

单元测试涵盖以下方面：

1. **编码解码测试** (`TestCBA`)
   - 字符串编码解码
   - 字典编码解码
   - 列表编码解码
   - 中文字符编码解码

2. **爬虫功能测试** (`TestOMIMCrawler`)
   - 初始化测试
   - JSON 文件保存和加载测试
   - 疾病列表获取测试
   - 疾病详情获取测试
   - OMIM ID 处理流程测试

3. **数据加载测试** (`TestLoadOMIMIds`)
   - OMIM ID 加载测试
   - 去重功能测试

4. **集成测试** (`TestIntegration`)
   - 真实 API 调用测试（OMIM ID: 154700）
   - 真实 API 调用测试（OMIM ID: 100070）

### 运行测试

```bash
# 安装测试依赖
pip install pytest python-dotenv

# 运行所有测试
python -m pytest test_crawler.py -v -s

# 运行特定测试类
python -m pytest test_crawler.py::TestIntegration -v -s
```

### 测试结果

测试运行结果显示：
- 所有 15 个测试全部通过
- 编码解码功能正常
- API 调用功能正常
- 数据保存和加载功能正常
- 真实 API 调用成功获取疾病数据

## 验证结果

### 测试运行

使用 `test_run.py` 进行小规模测试（前 10 个 OMIM ID）：

```bash
python test_run.py
```

### 验证结果

测试运行结果：
- 总计处理 10 个 OMIM ID
- 成功获取 5 个疾病数据
- 失败 5 个（部分 OMIM ID 无对应疾病数据）
- 成功生成 Excel 汇总文件

### 数据验证

生成的文件：
- JSON 文件：`output/list/` 和 `output/info/` 目录
- Excel 文件：`output/excel/all_disease_info.xlsx`

数据验证：
- JSON 文件格式正确，包含完整的疾病信息
- Excel 文件包含所有必需字段
- 数据字段顺序符合文档要求

## 更新日志

### v1.1.0 (2026-06-25)

- 新增空数据 OMIM ID 记录功能
  - 自动记录查询结果为空的 OMIM ID
  - 保存到 `output/empty_omim_ids.json` 文件
  - 实现数据更新时间检查机制（默认 365 天）
  - 在未到更新时间前自动跳过空数据 OMIM ID 的请求
- 新增 Excel 文件包含无数据 OMIM ID 功能
  - Excel 汇总文件包含所有 OMIM ID
  - 新增 `DataStatus` 字段标识数据状态
  - 统计有数据和无数据的 OMIM ID 数量
- 优化爬虫性能
  - 避免重复请求空数据的接口
  - 减少不必要的 API 调用
- 新增 Git 配置
  - 创建 `.gitignore` 文件
  - 排除敏感文件和输出数据
  - 添加 Git 使用注意事项文档

### v1.0.0 (2026-06-25)

- 初始版本
- 实现疾病列表和详情数据爬取
- 支持 JSON 和 Excel 格式导出
- 添加编码解码工具函数
- 实现完整的单元测试
- 添加集成测试验证真实 API 调用
- 实现断点续爬功能
- 实现随机延迟避免请求过快
- 实现错误处理和日志记录