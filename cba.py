import base64
import json
import math
import sys
from typing import Any


def cba_decode(in_str: str) -> Any:
    """
    解码经过特殊处理的 Base64 字符串

    Args:
        in_str: 输入的编码字符串

    Returns:
        解析后的 JSON 对象
    """
    median = math.ceil(len(in_str) / 2)
    str_base64 = in_str[median:] + in_str[:median]
    decoded_str = base64.b64decode(str_base64).decode('utf-8')
    return json.loads(decoded_str)


def cba_encode(data: Any) -> str:
    """
    将 JSON 对象编码为特殊处理的 Base64 字符串

    Args:
        data: 需要编码的 JSON 对象（字典、列表等）

    Returns:
        编码后的字符串
    """
    # JSON 序列化
    json_str = json.dumps(data, ensure_ascii=False)
    # Base64 编码
    encoded_bytes = base64.b64encode(json_str.encode('utf-8'))
    encoded_str = encoded_bytes.decode('utf-8')
    # 从中点切分并交换位置
    median = math.ceil(len(encoded_str) / 2)
    return encoded_str[median:] + encoded_str[:median]


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print('Usage: python cba.py decode/encode <input_string>')
        sys.exit(1)
    if sys.argv[1] == 'decode':
        print(cba_decode(sys.argv[2]))
    elif sys.argv[1] == 'encode':
        print(cba_encode(json.loads(sys.argv[2])))
    else:
        print('Usage: python cba.py decode/encode <input_string>')
        sys.exit(1)
