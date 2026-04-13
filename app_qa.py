import streamlit as st
import time
from rag import RagService
import config_data

# 标题
st.title('智能客服问答')
st.divider() # 分隔符

if 'rag_service' not in st.session_state:
    st.session_state['rag_service'] = RagService()

if "message" not in st.session_state:
    st.session_state["message"] = [{'role': 'assistant', 'content': '你好，有什么可以帮助你？'}]

for message in st.session_state["message"]:
    st.chat_message(message['role']).write(message['content'])


# 用户输入框
prompt = st.chat_input()

if prompt:
    # 在页面输出
    st.chat_message("user").write(prompt)
    st.session_state["message"].append({'role': 'user', 'content': prompt})
    ai_res_list = []
    with st.spinner("AI思考中。。。"):
        # res = st.session_state['rag_service'].chain.invoke({"input": prompt}, config_data.session_config)
        res_stream = st.session_state['rag_service'].chain.stream({"input": prompt}, config_data.session_config)
        # yield
        def capture(generator, cache_list):
            for chunk in generator:
                cache_list.append(chunk)
                yield chunk
        # st.chat_message("assistant").write(res)
        st.chat_message("assistant").write_stream(capture(res_stream, ai_res_list))
        # st.session_state["message"].append({'role': 'assistant', 'content': res})
        # 历史记录保存
        st.session_state["message"].append({'role': 'assistant', 'content': ''.join(ai_res_list)})
        # ['a', 'b', 'c']   ''.join(list) -> abc