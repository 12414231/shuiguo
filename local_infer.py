# -*- coding: utf-8 -*-
"""
智能农业顾问本地推理脚本 (模块化改造版, 支持流式输出)
此文件可以被其他脚本导入，提供本地模型推理能力
"""

from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

# ==========================================
# 1. 配置区域
# ==========================================
MODEL_PATH = r"D:\tools\Models\huahuo2"

# ==========================================
# 2. 全局加载模型 (程序启动时只加载一次)
# ==========================================
print("正在加载模型，请稍候... (这可能需要几十秒)")
tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH, trust_remote_code=True)

model = AutoModelForCausalLM.from_pretrained(
    MODEL_PATH,
    device_map="auto",
    torch_dtype=torch.float16,  # 使用半精度
    trust_remote_code=True
).eval()  # 设置为评估模式

print(f"模型加载成功！当前运行设备: {next(model.parameters()).device}")


# ==========================================
# 3. 定义流式推理生成器函数 (修改版，支持传参)
# ==========================================
def generate_stream(user_query: str, temperature=0.2, top_p=0.8, repeat_penalty=1.0, **kwargs):
    """
    根据用户输入，生成本地模型的回答，以生成器形式逐token输出

    Args:
        user_query (str): 用户的问题
        temperature (float): 生成温度
        top_p (float): 核采样参数
        repeat_penalty (float): 重复惩罚系数 (注意: transformers generate 默认无此参数)
        **kwargs: 其他传递给 model.generate 的参数

    Yields:
        str: 模型生成的单个token或一小段文本
    """
    # --- 核心格式对齐 ---
    full_prompt = f"根据农业技术知识回答苹果种植问题\n问题：{user_query}"
    inputs = tokenizer(full_prompt, return_tensors="pt").to(model.device)

    # 将接收到的参数传递给 generate 函数
    generate_kwargs = {
        "max_new_tokens": 256,
        "temperature": temperature,
        "top_p": top_p,
        "do_sample": True,
        "pad_token_id": tokenizer.eos_token_id,  # 避免警告
    }

    # 将额外的参数也合并进去
    generate_kwargs.update(kwargs)

    generated_ids = model.generate(**inputs, **generate_kwargs)

    # 解码完整输出
    response = tokenizer.decode(generated_ids[0], skip_special_tokens=True)
    # 提取模型生成的回答部分
    answer = response[len(full_prompt):].strip()

    # 模拟流式输出，按字符或按词返回
    # 为了更好的体验，可以按句子或词语分割
    import re
    sentences = re.split(r'([。！？])', answer)
    sentences = [sentences[i] + (sentences[i + 1] if i + 1 < len(sentences) else '')
                 for i in range(0, len(sentences), 2) if sentences[i]]

    for sentence in sentences:
        yield sentence
        # 可以加入少量延迟模拟真实流式效果，但通常不需要
        # import time; time.sleep(0.05)


# 为了兼容旧的非流式调用，保留原函数 (修改版，支持传参)
def get_model_response(user_query: str, temperature=0.2, top_p=0.8, repeat_penalty=1.0, **kwargs) -> str:
    """
    根据用户输入，获取本地模型的完整回答
    """
    full_prompt = f"根据农业技术知识回答苹果种植问题\n问题：{user_query}"
    inputs = tokenizer(full_prompt, return_tensors="pt").to(model.device)

    # 将接收到的参数传递给 generate 函数
    generate_kwargs = {
        "max_new_tokens": 256,
        "temperature": temperature,
        "top_p": top_p,
        "do_sample": True,
        "pad_token_id": tokenizer.eos_token_id,
    }

    # 将额外的参数也合并进去
    generate_kwargs.update(kwargs)

    with torch.no_grad():
        outputs = model.generate(**inputs, **generate_kwargs)

    response = tokenizer.decode(outputs[0], skip_special_tokens=True)
    answer = response[len(full_prompt):].strip()
    return answer


# ==========================================
# 4. 主程序 (保持原有功能，当脚本直接运行时执行)
# ==========================================
def main():
    print("\n" + "=" * 40)
    print("    欢迎使用智能农业顾问 (本地版)")
    print("    输入 'quit' 可随时退出")
    print("=" * 40)

    while True:
        try:
            user_query = input("\n👨🌾 请问您遇到了什么农业问题？: ").strip()

            if user_query.lower() in ['quit', 'exit', '退出', '']:
                print("感谢使用，再见！")
                break

            # 调用流式生成器 (使用默认参数)
            print(f"\n✅ 顾问回答: ", end="", flush=True)
            for chunk in generate_stream(user_query):
                print(chunk, end="", flush=True)
            print()  # 换行

        except KeyboardInterrupt:
            print("\n\n程序被用户中断。")
            break
        except Exception as e:
            print(f"\n❌ 发生错误: {e}")


if __name__ == "__main__":
    main()