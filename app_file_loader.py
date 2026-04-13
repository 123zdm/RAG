"""
基于Steamlit 完成WEB网页上传服务 （Web框架）

简要介绍
基于tornada框架 快速搭建Web应用的python库，封装了大量常用组件方法，支持大量数据表、图表等对象的渲染，支持网格化、响应式布局。可以让不了解前端的人快速搭建网站

streamlit: 当WEB页面元素发生变化，代码重新执行一次
—— 缺点：造成状态的丢失
"""
import streamlit as st
from knowledge_base import KnowledgeBaseServer
import time

# 添加网页标题
st.title('知识库更新服务')

# file_uploader
uploader_file = st.file_uploader(
    "请上传txt文件",
    type=["txt"],
    accept_multiple_files=False # 仅接受一个文件上传
)
count = 0
# st.session_state() # 就是是字典 —— 状态不会刷新
if "service" not in st.session_state:
    st.session_state["service"] = KnowledgeBaseServer()

if uploader_file is not None:
    # 提取文件信息
    file_name = uploader_file.name
    file_type = uploader_file.type
    file_size = uploader_file.size / 1024 # KB

    st.subheader(f"文件名：{file_name}")
    st.write(f"格式：{file_type}, 大小：{file_size:.2f} KB")

    # 获取文件内容 得到的是字节数组 bytes 需要变成字符串 (.decode("utf-8"))
    text = uploader_file.getvalue().decode("utf-8")
    # st.write(text)
    with st.spinner("载入知识库中。。。"): # 在spinner 内的代码 执行过程中，会有转圈动画
        time.sleep(1)
        results = st.session_state["service"].uploader_by_str(text, file_name)
        st.write(results)