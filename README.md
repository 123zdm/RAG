# 简易 RAG 智能客服示例

基于 **LangChain + Chroma + 阿里云通义（DashScope 向量 / ChatTongyi）** 的检索增强问答，带 Streamlit 界面与离线检索评测脚本。

## 功能概览

- **问答**：根据本地向量库检索相关片段，结合多轮对话历史生成回答（`app_qa.py`）。
- **知识库更新**：上传 TXT，切块写入 Chroma；相同内容 MD5 已存在则跳过（`app_file_loader.py`）。
- **检索评测**：用标注好的「问题 → 相关文件名」计算 Hit@K、Recall@K 等（`eval_retrieval.py`）。

## 目录结构

| 路径 | 说明 |
|------|------|
| `config_data.py` | 向量库路径、分块参数、`retrieve_top_k`、模型名等 |
| `knowledge_base.py` | 文本入库、Chroma 持久化 |
| `vector_stores.py` | 封装向量库与 Retriever（可选 MMR） |
| `rag.py` | RAG 链与对话历史 |
| `file_history_store.py` | 会话历史 JSON 文件存储 |
| `app_qa.py` | Streamlit 问答页 |
| `app_file_loader.py` | Streamlit 上传入库页 |
| `eval_retrieval.py` | 离线检索指标脚本 |
| `eval_golden.json` | 评测用标注（可复制 `eval_golden.sample.json` 修改） |
| `data/` | 示例知识文本（`.txt`） |
| `chroma_db/` | 向量库持久化目录（运行后生成） |

## 环境准备

1. Python 3.10+（建议）
2. 安装依赖（示例，可按你环境微调）：

```bash
pip install langchain langchain-core langchain-community langchain-chroma chromadb streamlit dashscope
```

3. 配置 **DashScope API Key**（通义），例如：

```bash
# Windows PowerShell
$env:DASHSCOPE_API_KEY="你的Key"
```

（具体变量名以 `dashscope` / LangChain 文档为准。）

## 运行方式

```bash
# 智能客服（浏览器打开 Streamlit 提示的地址）
streamlit run app_qa.py

# 知识库上传
streamlit run app_file_loader.py

# 命令行直接测一条（见 rag.py 末尾）
python rag.py

# 检索评测（需已建好 chroma、且 eval_golden.json 与知识库 source 文件名一致）
python eval_retrieval.py
```

## 配置要点（`config_data.py`）

- **`retrieve_top_k`**：检索返回前 K 条片段。
- **`use_mmr` / `mmr_fetch_k`**：开启 MMR 可减轻相邻重复块（默认关闭）。
- **`embedding_model_name`**：入库与查询须一致，勿随意更换而不重建向量库。
- **`debug_print_prompt`**：调试时可 `True` 打印完整 Prompt。

## 评测说明（简要）

检索层常用指标：**Hit@K**（Top-K 是否命中任一相关文档）、**Recall@K**、**Precision@K**、**MRR**。脚本内注释有更完整说明。  
生成答案质量需单独评估（与检索指标分开汇报）。

## 终端跑脚本「没有任何输出」时

1. 先确认真的是在用 Python 执行：在**项目根目录**执行 `python --version`；若报错或闪一下没字，改用 **`py -3 rag.py`**（Windows 常用）。
2. 关闭「应用执行别名」里对 `python.exe` 的占位（设置 → 应用 → 应用执行别名），避免点到微软商店占位程序。
3. 运行后应先看到 **`正在初始化 RAG…`** 或 **`eval_retrieval 启动…`**；若仍完全空白，把完整命令与 `where python` 结果发出来排查。
4. 需要无缓冲输出时可：`python -u rag.py`。

## 说明

本项目用于学习与演示。