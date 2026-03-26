from docx_utils import DocxHandler
from RPE_ga import Reverse_Prompt_Engineering
from openai import OpenAI
import os
import sys

# ===================== 配置项 =====================
API_KEY = "sk-cp-KH4Pb4yMI5rav0ejzXlc8W83EAaR6Kc1WetTexeFElwsf5L0Jk9GqgCnmTtKGZXJftDYaDv9ha8jvCV86kOx4eil549eXF6wkMNjycM3qPRo9GosKeSBimY"
BASE_URL = "https://api.minimax.chat/v1"
MODEL_NAME = "MiniMax-M2.7"

DATASET_DIR = "Dataset"
OUTPUT_DIR = "output"
SOURCE_DOCX = os.path.join(DATASET_DIR, "参考文档.docx")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "生成文章.docx")
# ==================================================

# ===================== 修复输入BUG =====================
def safe_input(prompt):
    print(prompt, end="", flush=True)
    return input().strip()

def main():
    os.makedirs(DATASET_DIR, exist_ok=True)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("📖 正在读取完整全文（无长度限制）...")
    full_text = DocxHandler.read_full_docx(SOURCE_DOCX)

    if not full_text or len(full_text.strip()) == 0:
        print("❌ 文档为空或读取失败")
        return

    print(f"✅ 全文读取完成！总长度：{len(full_text)} 字符")
    print("📑 正在识别文章结构、章节、段落与格式...")

    print("\n🚀 启动遗传算法，生成最优全文写作提示词...")
    rpe = Reverse_Prompt_Engineering(API_KEY, BASE_URL, MODEL_NAME, X=3, N=3)
    best_prompt, best_score = rpe.run(full_text)

    print("\n" + "="*70)
    print("✅ 已生成【最优全文写作提示词】")
    print(f"🎯 评分：{best_score:.4f}")
    print("="*70)

    print("\n请输入本次写作的核心信息：")
    topic = safe_input("📌 文章主题：")
    keywords = safe_input("🔑 关键词（逗号分隔）：")
    content = safe_input("📊 核心内容与数据：")

    print("\n📝 正在生成结构完整的正式中文文章...")
    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    final_prompt = f"""
{best_prompt}

写作要求：
主题：{topic}
关键词：{keywords}
核心内容：{content}

严格按照参考文档的章节数量、结构、格式、段落顺序生成完整文章，
不省略章节、不缩写内容，全部使用正式书面中文，
直接输出完整正文。
"""

    result = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": final_prompt}]
    )

    article = result.choices[0].message.content
    DocxHandler.save_to_docx(article, OUTPUT_FILE)

    print("\n🎉 任务完成！文章已保存至 output 文件夹")

if __name__ == "__main__":
    main()