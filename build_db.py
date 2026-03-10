# build_db.py
import os

# 设置环境变量以解决库冲突
os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'

import sys
import traceback

# 将项目根目录添加到模块搜索路径
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__))))


def main():
    try:
        # 在 try 块内部进行导入，这样能捕获导入错误
        from src.retrieval.preprocess import build_vector_store

        print("开始构建向量知识库...")
        build_vector_store()  # 这个函数内部会处理所有的细节
        print("\n🎉 向量知识库构建成功！")
        print("文件已保存在 ./data/vectorstore_faiss/ 目录下。")
    except ImportError as e:
        print(f"\n❌ 导入模块失败: {e}")
        traceback.print_exc()
    except Exception as e:
        print(f"\n❌ 构建失败: {e}")
        traceback.print_exc()


if __name__ == "__main__":
    main()