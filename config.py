import os

# === API 配置（演示版使用默认值即可，无需真实 Key）===
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "sk-demo")
CHAT_MODEL = "qwen-plus"
EMBEDDING_MODEL = "text-embedding-v3"

# === 知识库配置 ===
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
TOP_K = 3
KNOWLEDGE_DIR = "./docs"

# === 工作流配置 ===
MAX_RETRY = 3
AUTO_APPROVE_THRESHOLD = 5000  # 超过此金额需要审批