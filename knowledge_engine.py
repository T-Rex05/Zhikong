"""
极简知识引擎（演示版）
- 无需 FAISS / Embedding / LLM
- 用关键词匹配实现类似 RAG 的效果
"""
import os
from dataclasses import dataclass
from config import KNOWLEDGE_DIR

@dataclass
class KnowledgeChunk:
    source: str
    content: str

class KnowledgeEngine:
    def __init__(self):
        self.chunks: list[KnowledgeChunk] = []

    def build(self, docs_dir: str = KNOWLEDGE_DIR):
        """读取 docs 目录下的 .txt 文件"""
        self.chunks = []
        if not os.path.isdir(docs_dir):
            print(f"  ⚠ 知识库目录不存在: {docs_dir}")
            return
        for root, _, files in os.walk(docs_dir):
            for name in files:
                if not name.endswith(".txt"):
                    continue
                path = os.path.join(root, name)
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        content = f.read().strip()
                    if content:
                        self.chunks.append(KnowledgeChunk(source=path, content=content))
                except Exception as e:
                    print(f"  ⚠ 读取失败: {path} | {e}")
        print(f"  知识库就绪: {len(self.chunks)} 个文档")

    def search(self, query: str, top_k: int = 3) -> str:
        """关键词匹配搜索（无需向量库）"""
        if not self.chunks:
            return "知识库未初始化"
        keywords = [k for k in query.replace("/", " ").split() if k]
        scored: list[tuple[int, KnowledgeChunk]] = []
        for c in self.chunks:
            score = sum(1 for kw in keywords if kw in c.content)
            scored.append((score, c))
        scored.sort(key=lambda x: x[0], reverse=True)
        picked = [c for score, c in scored[:top_k] if score > 0]
        if not picked:
            picked = scored[:1]  # 兜底返回一条
        return "\n---\n".join([p[1].content for p in picked])

# 全局单例
knowledge_engine = KnowledgeEngine()