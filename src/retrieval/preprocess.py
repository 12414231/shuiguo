# src/retrieval/preprocess.py
import os
import sys
from pathlib import Path

# 将项目根目录添加到模块搜索路径
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

# --- 导入配置文件 ---
try:
    from src.config import config
except ImportError:
    print("错误: 无法导入 src.config。请检查文件结构和配置文件。")
    sys.exit(1)


# --- 1. 文档加载 (Document Loading) ---
def load_documents_from_directory():
    """从指定目录加载所有支持的文档"""
    docs = []
    documents_dir = Path(config.DOCUMENTS_DIR)

    if not documents_dir.exists():
        print(f"错误: 文档目录不存在: {documents_dir}")
        return []

    # --- 旧的导入方式 (与 langchain 0.1.x 兼容) ---
    from langchain.document_loaders import PyPDFLoader, TextLoader, CSVLoader, Docx2txtLoader

    for file_path in documents_dir.rglob('*'):
        if file_path.is_file():
            print(f"正在加载 {file_path.name}...")
            loader = None

            if file_path.suffix.lower() == '.pdf':
                loader = PyPDFLoader(str(file_path))
            elif file_path.suffix.lower() in ['.txt', '.md']:
                loader = TextLoader(str(file_path), encoding='utf-8')
            elif file_path.suffix.lower() == '.csv':
                loader = CSVLoader(str(file_path))
            elif file_path.suffix.lower() in ['.docx', '.doc']:
                loader = Docx2txtLoader(str(file_path))

            if loader:
                docs.extend(loader.load())

    print(f"[1/4] 文档加载完成，共加载 {len(docs)} 个文档。")
    return docs


# --- 2. 文档分割 (Document Splitting) ---
def split_documents(documents):
    """分割文档"""
    # --- 旧的导入方式 (与 langchain 0.1.x 兼容) ---
    from langchain.text_splitter import RecursiveCharacterTextSplitter

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
        length_function=len,
        is_separator_regex=False,
    )
    split_docs = text_splitter.split_documents(documents)
    print(f"[2/4] 文档分割完成，共生成 {len(split_docs)} 个文本块。")
    return split_docs


# --- 3. 构建和加载向量存储 (Vector Store) ---
def build_vector_store():
    """构建向量存储。此函数可在应用启动时调用一次."""
    print("正在构建知识库...")
    raw_docs = load_documents_from_directory()
    split_docs = split_documents(raw_docs)

    # --- 旧的导入方式 (与 langchain 0.1.x 兼容) ---
    from langchain_community.vectorstores import FAISS
    from langchain_community.embeddings import HuggingFaceBgeEmbeddings

    # 使用 bge-large-zh-v1.5 的 int8 量化版本，减少资源占用和设备冲突
    embeddings = HuggingFaceBgeEmbeddings(
        model_name="BAAI/bge-large-zh-v1.5",
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True},
        query_instruction="为这个句子生成表示以用于检索相关文章"
    )

    # 创建向量存储
    vectorstore = FAISS.from_documents(split_docs, embeddings)

    # 保存向量存储到本地
    vectorstore.save_local(config.DATA_DIR / "vectorstore_faiss")
    print("知识库构建完成！")


def load_vector_store():
    """加载已构建的向量存储"""
    # --- 旧的导入方式 (与 langchain 0.1.x 兼容) ---
    from langchain_community.vectorstores import FAISS
    from langchain_community.embeddings import HuggingFaceBgeEmbeddings

    # 加载时也必须使用相同的嵌入模型
    embeddings = HuggingFaceBgeEmbeddings(
        model_name="BAAI/bge-large-zh-v1.5",  # 使用相同的模型名称
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True},
        query_instruction="为这个句子生成表示以用于检索相关文章"
    )

    try:
        vectorstore = FAISS.load_local(config.DATA_DIR / "vectorstore_faiss", embeddings,
                                       allow_dangerous_deserialization=True)
        print("已加载现有知识库。")
        return vectorstore
    except FileNotFoundError:
        print("未找到现有知识库，正在为您创建一个新的。")
        build_vector_store()
        vectorstore = FAISS.load_local(config.DATA_DIR / "vectorstore_faiss", embeddings,
                                       allow_dangerous_deserialization=True)
        return vectorstore