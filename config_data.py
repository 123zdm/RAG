md5_path = "./md5.txt"
collection_name = 'rag'
persist_directory = './chroma_db'

chunk_size = 1000
chunk_overlap = 100
separators = ['\n\n', '\n', '.', '!', '?', '。', '！', '？', ' ', '']
max_split_char_number = 1000 # 文本分割的阈值

# 向量检索：返回前 K 条文档片段（不是「相似度阈值」）
retrieve_top_k = 4
# True 时用 MMR，先多取 fetch_k 条再多样性筛选，减轻相邻块重复
use_mmr = False
mmr_fetch_k = 20

# 是否在终端打印完整 Prompt（调试开、上线关）
debug_print_prompt = False

embedding_model_name = 'text-embedding-v4'
chat_model_name = "qwen3-max"

session_config = {
    "configurable": {
        "session_id": "user_001"
    }
}