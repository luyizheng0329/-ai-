"""
配置文件
存储 API 密钥和其他配置信息
"""

# API 配置
# 支持多个 API 提供商

# DeepSeek API (推荐 - 性价比高)
DEEPSEEK_API_KEY = "sk-5b335dc54f764f27bb6c0c8662428001"
DEEPSEEK_API_BASE = "https://api.deepseek.com"
DEEPSEEK_MODEL = "deepseek-chat"

# OpenAI API
OPENAI_API_KEY = "your-openai-api-key"
OPENAI_API_BASE = "https://api.openai.com/v1"
OPENAI_MODEL = "gpt-3.5-turbo"

# 通义千问 API
QWEN_API_KEY = "your-qwen-api-key"
QWEN_API_BASE = "https://dashscope.aliyuncs.com/compatible-mode/v1"
QWEN_MODEL = "qwen-turbo"

# 默认使用的配置
DEFAULT_API_KEY = DEEPSEEK_API_KEY
DEFAULT_API_BASE = DEEPSEEK_API_BASE
DEFAULT_MODEL = DEEPSEEK_MODEL

# Agent 配置
MAX_ITERATIONS = 10  # 最大迭代次数
TEMPERATURE = 0.7    # 温度参数
MAX_TOKENS = 2000    # 最大生成 token 数

# 工具配置
WIKIPEDIA_TIMEOUT = 10  # 维基百科搜索超时时间（秒）
WIKIPEDIA_MAX_LENGTH = 500  # 维基百科返回内容最大长度
