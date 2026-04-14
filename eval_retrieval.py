"""
离线评测检索层（不调用大模型），用于回答「召回率多少」类问题。

常见指标：
- Recall@K：每个查询有人工标注的相关集合 G（如相关文件名或 chunk_id）。
  检索得到 Top-K 文档集合 R。Recall@K = |R∩G| / |G|，多条查询取平均（宏平均）。
  若每条只标一个「必须命中的来源」，Recall@K 等价于该条是否命中，和 Hit@K 一致。
- Hit@K：Top-K 里是否至少命中一个相关项（0/1），再对查询取平均。也叫 Success@K。
- Precision@K：|R∩G| / K（Top-K 里有多少是相关的）。
- MRR：看第一个相关结果排在第几位，得分 1/rank，再对查询平均。
- nDCG：带相关性等级、考虑排序位置的指标，需要更细标注。

注意：没有标注数据就无法得到客观 Recall；只能报「人工标注 N 条，Recall@4=…」。
生成答案的质量需单独评（ROUGE、人工、或 LLM-as-judge），不要和检索 Recall 混为一谈。

用法：
  python eval_retrieval.py                    # 使用同目录下 eval_golden.json
  python eval_retrieval.py path/to/golden.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from langchain_community.embeddings import DashScopeEmbeddings

import config_data as config
from vector_stores import VectorStoreService


def _doc_sources(docs) -> list[str]:
    out = []
    for d in docs:
        src = (d.metadata or {}).get("source") or ""
        out.append(str(src))
    return out


def hit_at_k(retrieved_sources: list[str], gold: set[str], k: int) -> float:
    top = set(retrieved_sources[:k])
    return 1.0 if (top & gold) else 0.0


def recall_at_k(retrieved_sources: list[str], gold: set[str], k: int) -> float:
    """相关集合 G 中，在 Top-K 里至少出现过一次的比例。"""
    if not gold:
        return 0.0
    top = set(retrieved_sources[:k])
    return len(top & gold) / len(gold)


def precision_at_k(retrieved_sources: list[str], gold: set[str], k: int) -> float:
    top = retrieved_sources[:k]
    if not top:
        return 0.0
    return sum(1 for s in top if s in gold) / len(top)


def mrr(retrieved_sources: list[str], gold: set[str]) -> float:
    for i, s in enumerate(retrieved_sources, start=1):
        if s in gold:
            return 1.0 / i
    return 0.0


def load_golden(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("golden 文件应为 JSON 数组")
    return data


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    base = Path(__file__).resolve().parent
    golden_path = Path(sys.argv[1]) if len(sys.argv) > 1 else base / "eval_golden.json"
    print("eval_retrieval 启动…", flush=True)
    if not golden_path.is_file():
        print(f"未找到标注文件: {golden_path}")
        print("请复制 eval_golden.sample.json 为 eval_golden.json 并按你的知识库填写。")
        sys.exit(1)

    items = load_golden(golden_path)
    embed = DashScopeEmbeddings(model=config.embedding_model_name)
    retriever = VectorStoreService(embed).get_retriever()
    k = config.retrieve_top_k

    hits, recalls, precs, mrrs = [], [], [], []

    for row in items:
        q = row["query"]
        gold = set(row.get("relevant_sources") or [])
        docs = retriever.invoke(q)
        sources = _doc_sources(docs)

        hits.append(hit_at_k(sources, gold, k))
        recalls.append(recall_at_k(sources, gold, k))
        precs.append(precision_at_k(sources, gold, k))
        mrrs.append(mrr(sources, gold))

        print(f"Q: {q}")
        print(f"  Top-{k} sources: {sources[:k]}")
        print(f"  gold: {gold}")

    n = len(items)
    if n == 0:
        print("标注为空")
        return

    print("-" * 40)
    print(f"查询数: {n}，评测 Top-K 与配置 retrieve_top_k 一致: K={k}")
    print(f"Hit@{k} (平均): {sum(hits) / n:.4f}")
    print(f"Recall@{k} (平均): {sum(recalls) / n:.4f}")
    print(f"Precision@{k} (平均): {sum(precs) / n:.4f}")
    print(f"MRR (平均): {sum(mrrs) / n:.4f}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"运行出错: {e}", file=sys.stderr, flush=True)
        raise
