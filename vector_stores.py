from langchain_chroma import Chroma

import config_data

class VectorStoreService(object):
    def __init__(self, embedding):
        """
        :param embedding: 嵌入模型的传入
        """
        self.embedding = embedding

        self.vector_store = Chroma(
            collection_name=config_data.collection_name,
            embedding_function=self.embedding,
            persist_directory=config_data.persist_directory,
        )
    def get_retriever(self):
        """
        返回向量检索器，方便加入chain
        :return:
        """
        k = config_data.retrieve_top_k
        if config_data.use_mmr:
            return self.vector_store.as_retriever(
                search_type="mmr",
                search_kwargs={"k": k, "fetch_k": max(k, config_data.mmr_fetch_k)},
            )
        return self.vector_store.as_retriever(search_kwargs={"k": k})

if __name__ == '__main__':
    from langchain_community.embeddings import DashScopeEmbeddings
    retriever = VectorStoreService(
        DashScopeEmbeddings(model=config_data.embedding_model_name)
    ).get_retriever()
    res = retriever.invoke("我的体重100斤，尺码推荐")
    print(res)