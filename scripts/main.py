#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
杠精小队 - 多模型协同辩论优化系统
核心执行脚本
"""

import asyncio
import json
import pickle
import os
import time
from typing import Dict, List, Any, Optional
from openai import OpenAI

# 加载模型配置
def load_model_config() -> Dict:
    """加载模型配置文件"""
    config_file = os.path.join(os.path.dirname(__file__), "model_config.json")
    if os.path.exists(config_file):
        with open(config_file, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

# API 调用函数
async def call_llm_api(model_config: Dict[str, str], prompt: str) -> str:
    """调用 LLM API"""
    model_name = model_config.get("model_name", "deepseek-chat")
    api_key = model_config.get("api_key", "")
    base_url = model_config.get("base_url", "https://api.deepseek.com")
    
    openai_client = OpenAI(
        api_key=api_key,
        base_url=base_url
    )
    
    try:
        response = openai_client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": "You are a helpful assistant"},
                {"role": "user", "content": prompt},
            ],
            stream=False
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"[API 调用失败] {str(e)}"

# 摘要提取函数
def extract_summary(text: str) -> str:
    """提取文本摘要"""
    # 提取首句
    sentences = text.split('。')
    first_sentence = sentences[0] if sentences else ""
    # 简单关键词提取（实际项目中可使用更复杂的算法）
    keywords = []
    # 限制摘要长度
    summary = f"{first_sentence}..."
    return summary[:50]  # 控制在50Token以内

# 相似度计算函数（简化版）
def calculate_similarity(text1: str, text2: str) -> float:
    """计算文本相似度"""
    # 简单的相似度计算（实际项目中可使用更复杂的算法）
    set1 = set(text1.lower().split())
    set2 = set(text2.lower().split())
    if not set1 or not set2:
        return 0.0
    return len(set1 & set2) / len(set1 | set2)

# 缓存管理
class CacheManager:
    """缓存管理器"""
    def __init__(self, cache_file: str = "debate_cache.pkl"):
        self.cache_file = cache_file
        self.cache = self._load_cache()
    
    def _load_cache(self) -> Dict[str, Any]:
        """加载缓存"""
        try:
            if os.path.exists(self.cache_file):
                with open(self.cache_file, 'rb') as f:
                    return pickle.load(f)
        except:
            pass
        return {}
    
    def save_cache(self):
        """保存缓存"""
        try:
            with open(self.cache_file, 'wb') as f:
                pickle.dump(self.cache, f)
        except:
            pass
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存"""
        return self.cache.get(key)
    
    def set(self, key: str, value: Any):
        """设置缓存"""
        self.cache[key] = value
        self.save_cache()
    
    def clear(self):
        """清空缓存"""
        self.cache = {}
        self.save_cache()

# 主辩论流程
class DebateOptimizer:
    """辩论优化器"""
    def __init__(self, domain_templates: Dict[str, Any]):
        self.domain_templates = domain_templates
        self.cache_manager = CacheManager()
    
    async def run_debate(self, question: str, domain: str, model_configs: Dict[str, Dict[str, str]]) -> Dict[str, Any]:
        """运行辩论流程"""
        # 检查领域是否支持
        if domain not in self.domain_templates:
            return {"error": f"不支持的领域：{domain}"}
        
        # 检查模型配置
        required_models = ["杠精1号", "杠精2号", "杠精3号", "友好杠精"]
        for model in required_models:
            if model not in model_configs:
                return {"error": f"缺少模型配置：{model}"}
        
        # 加载领域模板
        template = self.domain_templates[domain]
        word_count = template["word_count"]
        
        # 初始化结果
        results = {
            "question": question,
            "domain": domain,
            "rounds": {},
            "token_usage": {"input": 0, "output": 0}
        }
        
        try:
            # R1 观点生成
            print("\n=== R1 观点生成 ===")
            r1_prompts = {}
            for model in ["杠精1号", "杠精2号", "杠精3号"]:
                prompt = template["R1"][model].replace("{question}", question)
                r1_prompts[model] = prompt
            
            # 并行调用API
            r1_tasks = []
            for model, prompt in r1_prompts.items():
                r1_tasks.append(call_llm_api(model_configs[model], prompt))
            
            r1_responses = await asyncio.gather(*r1_tasks)
            
            # 处理R1结果
            r1_results = {}
            summary_pool = {}
            for i, model in enumerate(["杠精1号", "杠精2号", "杠精3号"]):
                response = r1_responses[i]
                r1_results[model] = response
                summary = extract_summary(response)
                summary_pool[model] = summary
                # 估算Token使用
                results["token_usage"]["input"] += len(r1_prompts[model]) // 4
                results["token_usage"]["output"] += len(response) // 4
            
            results["rounds"]["R1"] = r1_results
            results["summary_pool"] = summary_pool
            
            # 打印R1结果
            for model, response in r1_results.items():
                print(f"{model}: {response}")
            
            # R2 靶向质疑
            print("\n=== R2 靶向质疑 ===")
            r2_prompts = {}
            for model in ["杠精1号", "杠精2号", "杠精3号"]:
                # 收集其他模型的摘要
                other_summaries = []
                for other_model, summary in summary_pool.items():
                    if other_model != model:
                        # 计算相似度
                        similarity = calculate_similarity(summary_pool[model], summary)
                        if similarity < 0.3:  # 分歧>30%
                            other_summaries.append(f"{other_model}: {summary}")
                
                if other_summaries:
                    other_views = "\n".join(other_summaries)
                    prompt = template["R2"][model].replace("[列出其余观点]", other_views)
                else:
                    prompt = template["R2"][model].replace("[列出其余观点]", "无分歧观点")
                
                r2_prompts[model] = prompt
            
            # 并行调用API
            r2_tasks = []
            for model, prompt in r2_prompts.items():
                r2_tasks.append(call_llm_api(model_configs[model], prompt))
            
            r2_responses = await asyncio.gather(*r2_tasks)
            
            # 处理R2结果
            r2_results = {}
            for i, model in enumerate(["杠精1号", "杠精2号", "杠精3号"]):
                response = r2_responses[i]
                r2_results[model] = response
                # 估算Token使用
                results["token_usage"]["input"] += len(r2_prompts[model]) // 4
                results["token_usage"]["output"] += len(response) // 4
            
            results["rounds"]["R2"] = r2_results
            
            # 打印R2结果
            for model, response in r2_results.items():
                print(f"{model}: {response}")
            
            # R3 精准回应
            print("\n=== R3 精准回应 ===")
            r3_prompts = {}
            for model in ["杠精1号", "杠精2号", "杠精3号"]:
                # 收集针对该模型的质疑
                objections = []
                for other_model, response in r2_results.items():
                    if model in response:
                        objections.append(f"{other_model}: {response}")
                
                if objections:
                    objection_content = "\n".join(objections)
                    prompt = template["R3"][model].replace("[列出质疑]", objection_content)
                else:
                    prompt = template["R3"][model].replace("[列出质疑]", "无针对你的质疑")
                
                r3_prompts[model] = prompt
            
            # 并行调用API
            r3_tasks = []
            for model, prompt in r3_prompts.items():
                r3_tasks.append(call_llm_api(model_configs[model], prompt))
            
            r3_responses = await asyncio.gather(*r3_tasks)
            
            # 处理R3结果
            r3_results = {}
            for i, model in enumerate(["杠精1号", "杠精2号", "杠精3号"]):
                response = r3_responses[i]
                r3_results[model] = response
                # 估算Token使用
                results["token_usage"]["input"] += len(r3_prompts[model]) // 4
                results["token_usage"]["output"] += len(response) // 4
            
            results["rounds"]["R3"] = r3_results
            
            # 打印R3结果
            for model, response in r3_results.items():
                print(f"{model}: {response}")
            
            # R4 主持总结
            print("\n=== R4 主持总结 ===")
            # 准备总结输入
            summary_input = f"问题：{question}\n"
            summary_input += "\n各辩手观点摘要：\n"
            for model, summary in summary_pool.items():
                summary_input += f"{model}: {summary}\n"
            
            summary_input += "\n质疑内容：\n"
            for model, response in r2_results.items():
                summary_input += f"{model}: {response}\n"
            
            summary_input += "\n回应内容：\n"
            for model, response in r3_results.items():
                summary_input += f"{model}: {response}\n"
            
            # 生成总结 prompt
            prompt = template["R4"]["友好杠精"]
            r4_prompt = f"{summary_input}\n{prompt}"
            
            # 调用友好杠精 API
            r4_response = await call_llm_api(model_configs["友好杠精"], r4_prompt)
            
            # 处理R4结果
            results["rounds"]["R4"] = {"友好杠精": r4_response}
            # 估算Token使用
            results["token_usage"]["input"] += len(r4_prompt) // 4
            results["token_usage"]["output"] += len(r4_response) // 4
            
            # 打印R4结果
            print(f"友好杠精：{r4_response}")
            
            # 生成最终输出
            final_output = self._generate_final_output(results)
            
            return final_output
            
        except Exception as e:
            # 错误处理
            return {"error": f"执行过程中发生错误：{str(e)}"}
    
    def _generate_final_output(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """生成最终输出"""
        # 尝试解析R4的JSON输出
        r4_response = results["rounds"]["R4"]["友好杠精"]
        
        try:
            # 尝试从响应中提取JSON
            # 这里简化处理，实际项目中可能需要更复杂的JSON提取逻辑
            # 假设友好杠精会输出标准JSON
            debate_summary = json.loads(r4_response)
            if "debate_summary" not in debate_summary:
                raise ValueError("Invalid JSON format")
        except:
            # JSON解析失败，使用兜底格式
            debate_summary = {
                "debate_summary": {
                    "consensus_conclusion": "无法从辩论结果中提取共识结论",
                    "confidence_score": 0,
                    "action_suggestions": [],
                    "key_differences": [],
                    "process_overview": {
                        "total_rounds": 4,
                        "participants": ["杠精1号", "杠精2号", "杠精3号", "友好杠精"],
                        "token_usage": results["token_usage"]
                    }
                }
            }
        
        # 添加共识-分歧矩阵
        debate_summary["debate_summary"]["consensus_matrix"] = self._generate_consensus_matrix(results)
        
        return debate_summary
    
    def _generate_consensus_matrix(self, results: Dict[str, Any]) -> List[List[float]]:
        """生成共识-分歧矩阵"""
        models = ["杠精1号", "杠精2号", "杠精3号"]
        matrix = []
        
        for model1 in models:
            row = []
            for model2 in models:
                if model1 == model2:
                    row.append(1.0)  # 自身相似度为1
                else:
                    # 计算相似度
                    similarity = calculate_similarity(
                        results["rounds"]["R1"][model1],
                        results["rounds"]["R1"][model2]
                    )
                    row.append(round(similarity, 2))
            matrix.append(row)
        
        return matrix

# 主函数
async def main():
    """主函数"""
    # 加载领域模板
    with open(os.path.join(os.path.dirname(__file__), "..", "assets", "domain_templates.json"), "r", encoding="utf-8") as f:
        domain_templates = json.load(f)
    
    # 初始化辩论优化器
    optimizer = DebateOptimizer(domain_templates)
    
    # 从配置文件加载模型配置
    model_config_data = load_model_config()
    
    if not model_config_data:
        print("错误：未找到模型配置文件 model_config.json")
        print("请创建 scripts/model_config.json 并填入 4 个模型的 API 配置")
        return
    
    model_configs = model_config_data.get("models", {})
    
    # 检查配置完整性
    required_models = ["杠精 1 号", "杠精 2 号", "杠精 3 号", "友好杠精"]
    for model in required_models:
        if model not in model_configs:
            print(f"警告：缺少模型配置 {model}")
    
    # 示例输入
    question = "如何评估当前 AI 行业的投资机会？"
    domain = "金融投资"
    
    # 运行辩论
    result = await optimizer.run_debate(question, domain, model_configs)
    
    # 输出结果
    print("\n=== 最终结果 ===")
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    asyncio.run(main())