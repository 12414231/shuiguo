import os
import sys
import datetime

# 将项目根目录添加到 Python 路径中，以便可以导入根目录下的模块
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

import local_infer

from src.config import config


def query_knowledge_base_stream(query_text: str):
    """查询知识库，并返回一个用于流式输出的生成器"""
    try:
        from src.retrieval.preprocess import load_vector_store
        from langchain_community.vectorstores import FAISS
        from langchain_community.embeddings import HuggingFaceBgeEmbeddings
        from langchain.chains import RetrievalQA
        from langchain.prompts import PromptTemplate

        print(f"\n--- 开始处理新问题 ---\n问题: {query_text}")

        # --- 1. 加载向量库和嵌入模型 ---
        print("正在从本地加载向量知识库...")
        vectorstore = load_vector_store()

        # --- 2. 执行检索 ---
        print("正在检索相关文档...")
        docs = vectorstore.similarity_search(query_text, k=3)

        # --- 3. 构造 Prompt ---
        # 添加了禁止重复的指令
        context_str = "\n".join(doc.page_content for doc in docs)
        template = """
        请根据以下上下文（Context）来回答最后的问题。
        **重要：请确保您的回答内容简洁明了，避免任何不必要的语句重复。如果一个观点或事实已经表达过，请不要再次重复。**
        如果上下文中没有直接相关的信息，请不要说“我不知道”或“上下文中未提及”，
        而是根据您所掌握的通用农业知识，给出一个合理、科学、安全的建议。
        如果问题涉及具体的农药名称，请务必强调“需在当地农业技术人员指导下，严格按照说明书使用”。

        上下文:
        {context}

        问题: {question}
        回答:"""

        final_prompt = template.format(context=context_str, question=query_text)

        # --- 4. 记录日志 ---
        source_docs_info = []
        for i, doc in enumerate(docs):
            source_info = f"文档 {i + 1} 来源: {doc.metadata.get('source', 'Unknown')}\n内容片段: {doc.page_content[:200]}...\n"
            source_docs_info.append(source_info)

        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry_header = f"""
[{timestamp}]
问题: {query_text}
---
检索到的文档:
{chr(10).join(source_docs_info)}
---
最终回答: """

        with open("conversation_log.txt", "a", encoding="utf-8") as log_file:
            log_file.write(log_entry_header)

        # --- 5. 执行流式生成并返回 ---
        print("正在生成回答...")
        print(f"\n--- LLM 输入 (Prompt) ---\n{final_prompt}\n--- LLM 输入结束 ---")

        full_response = ""
        # **关键修改点：使用 config.MODEL_TEMPERATURE 访问配置，并传入防重复参数**
        for chunk in local_infer.generate_stream(
                final_prompt,
                temperature=config.MODEL_TEMPERATURE,  # 使用您自己的模型配置
                top_p=0.9,
                repeat_penalty=1.1,
                max_new_tokens=256
        ):
            full_response += chunk
            # 写入日志
            with open("conversation_log.txt", "a", encoding="utf-8") as log_file:
                log_file.write(chunk)
            yield chunk  # 将每个块返回给调用者（如Streamlit）

        # 在日志末尾添加分隔符
        with open("conversation_log.txt", "a", encoding="utf-8") as log_file:
            log_file.write(f"\n{'=' * 50}\n")

        print(f"\n--- LLM 输出 (Response) ---\n{full_response}\n--- LLM 输出结束 ---")

    except Exception as e:
        error_msg = f"查询知识库时发生错误: {e}"
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        error_log = f"[{timestamp}] 问题: {query_text}\n错误: {error_msg}\n{'=' * 50}\n"
        with open("conversation_log.txt", "a", encoding="utf-8") as log_file:
            log_file.write(error_log)
        yield error_msg  # 错误信息也要通过生成器返回


def query_knowledge_base(query_text: str):
    """查询知识库 (返回完整答案的旧版本)"""
    try:
        from src.retrieval.preprocess import load_vector_store
        from langchain_community.vectorstores import FAISS
        from langchain_community.embeddings import HuggingFaceBgeEmbeddings
        from langchain.chains import RetrievalQA
        from langchain.prompts import PromptTemplate
        from langchain_core.language_models.llms import LLM as BaseLLM

        print(f"\n--- 开始处理新问题 ---\n问题: {query_text}")

        # --- 加载向量库 ---
        print("正在从本地加载向量知识库...")
        vectorstore = load_vector_store()

        # --- 创建一个自定义的 LLM 类 ---
        class LocalModelLLM(BaseLLM):
            @property
            def _llm_type(self) -> str:
                return "custom_local_from_script"

            def _call(self, prompt: str, stop=None, run_manager=None, **kwargs) -> str:
                print(f"\n--- LLM 输入 (Prompt) ---\n{prompt}\n--- LLM 输入结束 ---")

                # **关键修改点：使用 config.MODEL_TEMPERATURE 访问配置，并传入防重复参数**
                response = local_infer.get_model_response(
                    prompt,
                    temperature=config.MODEL_TEMPERATURE,  # 使用您自己的模型配置
                    top_p=0.9,
                    repeat_penalty=1.1,
                    max_new_tokens=256
                )

                print(f"\n--- LLM 输出 (Response) ---\n{response}\n--- LLM 输出结束 ---")
                return response

        # --- 定义提示词模板 ---
        # 添加了禁止重复的指令
        template = """
        请根据以下上下文（Context）来回答最后的问题。
        **重要：请确保您的回答内容简洁明了，避免任何不必要的语句重复。如果一个观点或事实已经表达过，请不要再次重复。**
        如果上下文中没有直接相关的信息，请不要说“我不知道”或“上下文中未提及”，
        而是根据您所掌握的通用农业知识，给出一个合理、科学、安全的建议。
        如果问题涉及具体的农药名称，请务必强调“需在当地农业技术人员指导下，严格按照说明书使用”。

        上下文:
        {context}

        问题: {question}
        回答:"""

        QA_CHAIN_PROMPT = PromptTemplate(input_variables=["context", "question"], template=template)

        # --- 创建检索问答链 ---
        qa_chain = RetrievalQA.from_chain_type(
            llm=LocalModelLLM(),
            chain_type="stuff",
            retriever=vectorstore.as_retriever(search_kwargs={"k": 3}),
            chain_type_kwargs={"prompt": QA_CHAIN_PROMPT},
            return_source_documents=True,
            verbose=True
        )

        # --- 执行查询 ---
        result = qa_chain({"query": query_text})

        print("\n--- DEBUG: 检索到的源文档 ---")
        source_docs_info = []
        if 'source_documents' in result:
            for i, doc in enumerate(result['source_documents']):
                source_info = f"文档 {i + 1} 来源: {doc.metadata.get('source', 'Unknown')}\n内容片段: {doc.page_content[:200]}...\n"
                source_docs_info.append(source_info)
                print(source_info)
        else:
            print("警告：返回结果中没有 'source_documents' 字段。")
            source_docs_info.append("警告：未找到相关源文档。")

        final_answer = result['result']
        print(f"\n--- 最终答案 ---\n{final_answer}\n--- 答案结束 ---")

        # --- 保存问题记录 ---
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"""
[{timestamp}]
问题: {query_text}
---
检索到的文档:
{chr(10).join(source_docs_info)}
---
最终回答: {final_answer}
{'=' * 50}
"""
        with open("conversation_log.txt", "a", encoding="utf-8") as log_file:
            log_file.write(log_entry)

        return final_answer
    except Exception as e:
        error_msg = f"查询知识库时发生错误: {e}"
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        error_log = f"[{timestamp}] 问题: {query_text}\n错误: {error_msg}\n{'=' * 50}\n"
        with open("conversation_log.txt", "a", encoding="utf-8") as log_file:
            log_file.write(error_log)
        return error_msg