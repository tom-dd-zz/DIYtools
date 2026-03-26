from openai import OpenAI
import re
import os
import time
import datetime

class Reverse_Prompt_Engineering:
    def __init__(self, api_key, base_url, model="MiniMax-M2.7", X=3, N=3):
        self.X = X
        self.N = N
        self.model = model
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.save_folder = "iterativePrompts"
        os.makedirs(self.save_folder, exist_ok=True)

    def set_reference(self, full_text):
        self.reference_text = full_text

    # ========================== 保存提示词 + 评分 ==========================
    def save_prompt_with_score(self, title, prompt_content, score):
        if not prompt_content or len(prompt_content.strip()) < 10:
            print(f"❌ 内容无效，跳过保存：{title}")
            return

        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{title}.txt"
        save_path = os.path.join(self.save_folder, filename)

        content = f"【评分】{score:.4f}\n"
        content += "=" * 60 + "\n"
        content += prompt_content.strip()

        with open(save_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"✅ 已保存：{save_path}")

    # ========================== 【最终修复】生成初始提示词（自动重试，永不空） ==========================
    def initial_prompt_generation(self):
        base_prompt = f"""
你是专业的文章结构与写作提示词工程师，只使用中文思考与输出。
根据下面提供的完整参考文章，逆向推导并生成一条高质量的【全文写作提示词】。
该提示词需要包含：
1. 整体结构
2. 章节安排与顺序
3. 段落格式
4. 语言风格
5. 逻辑脉络

【重要规则】
- 必须把最终提示词放在 <PRO> 和 </PRO> 之间
- 只输出标签+提示词，不要多余内容
- 提示词必须完整、不为空、长度足够
- 禁止省略标签

【完整参考文章】：
{self.reference_text}
"""

        prompts = []
        max_retries = 5
        required = self.N

        print(f"\n🚀 开始生成 {required} 个初始提示词（自动重试，直到成功）...")

        while len(prompts) < required:
            try:
                res = self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": base_prompt}]
                ).choices[0].message.content.strip()

                match = re.findall(r'<PRO>([\s\S]*?)</PRO>', res, re.IGNORECASE)
                gen_prompt = ""
                if match:
                    gen_prompt = max(match, key=len).strip()

                if len(gen_prompt) >= 20:
                    prompts.append(gen_prompt)
                    print(f"✅ 初始提示词 {len(prompts)}/{required} 生成成功")
                    self.save_prompt_with_score(f"初始提示词_{len(prompts)}", gen_prompt, -1)
                else:
                    print(f"⚠️  提示词为空/过短，自动重试...")

            except Exception as e:
                print(f"⚠️  调用失败，自动重试... 错误：{str(e)}")

        print(f"\n📋 初始提示词全部生成完成：{len(prompts)} 个")
        return prompts

    # ========================== 评估函数 ==========================
    def evaluate(self, prompt):
        try:
            gen = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}]
            ).choices[0].message.content

            ref = set(self.reference_text)
            gen_set = set(gen)
            intersect = len(ref & gen_set)
            return min(0.98, max(0.2, intersect / len(ref))) if ref else 0.5
        except:
            return 0.5

    # ========================== 变异优化 ==========================
    def mutate(self, prompt):
        try:
            return self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": f"优化以下写作提示词，更精准、完整、专业：{prompt}"}]
            ).choices[0].message.content.strip()
        except:
            return prompt

    # ========================== 主运行（显示总耗时） ==========================
    def run(self, full_text):
        start_time = time.time()  # 开始计时

        print("\n======================================")
        print("  遗传算法提示词优化 - 开始运行")
        print("======================================")

        self.set_reference(full_text)
        population = self.initial_prompt_generation()
        best_score = 0
        best_prompt = population[0]

        for epoch in range(self.X):
            print(f"\n======= 第 {epoch + 1}/{self.X} 轮迭代 =======")
            scored = [(self.evaluate(p), p) for p in population]
            scored.sort(reverse=True, key=lambda x: x[0])

            current_best_score, current_best_prompt = scored[0]
            if current_best_score > best_score:
                best_score = current_best_score
                best_prompt = current_best_prompt

            print(f"最优评分：{best_score:.4f}")
            self.save_prompt_with_score(f"迭代_{epoch + 1}_最优提示词", best_prompt, best_score)

            top = [p for s, p in scored[:self.N]]
            mutated = [self.mutate(p) for p in top]
            population = top + mutated

        # 保存最终最优
        self.save_prompt_with_score("【最终最优提示词】", best_prompt, best_score)

        # ========================== 计算总耗时 ==========================
        end_time = time.time()
        total_seconds = end_time - start_time
        total_time = str(datetime.timedelta(seconds=int(total_seconds)))

        print("\n" + "="*50)
        print(f"✅ 算法全部完成！")
        print(f"🏆 最终最优评分：{best_score:.4f}")
        print(f"⏱ 总运行耗时：{total_time}")
        print("="*50)

        return best_prompt, best_score