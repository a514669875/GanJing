# 杠精小队 - 多模型协同辩论优化系统

## 简介
"杠精小队"是一个多模型协同辩论优化系统，通过4个异构大语言模型的结构化辩论，利用模型多样性互补盲点、交叉验证逻辑、激发深度思辨，输出高置信度、抗偏见、多视角融合的终极答案。

## 功能特点
- **多模型协同**：4个异构大语言模型并行辩论，提供多维度视角
- **结构化流程**：4轮辩论流程，从观点生成到靶向质疑、精准回应再到主持总结
- **Token优化**：系统级自动摘要，控制成本
- **高置信度输出**：交叉验证逻辑，减少单模型幻觉
- **多领域支持**：支持金融投资、股票基金、AI项目开发等多个领域

## 目录结构
```
.trae/skills/杠精小队/
├── SKILL.md          # SKILL定义文件
├── README.md         # 本说明文件
├── references/       # 格式要求和内容标准
│   └── format_requirements.md
├── scripts/          # 可执行脚本
│   └── main.py       # 主执行脚本
└── assets/           # 模板文件
    └── domain_templates.json  # 领域预设指令模板
```

## 安装和使用

### 安装
1. 确保已安装Python 3.7+
2. 安装依赖：
   ```bash
   pip install httpx pydantic rich
   ```
3. 将整个`杠精小队`目录复制到`.trae/skills/`目录下

### 使用方法
1. **命令行使用**：
   ```bash
   python .trae/skills/杠精小队/scripts/main.py
   ```

2. **集成到AGENT**：
   - 导入`DebateOptimizer`类
   - 调用`run_debate`方法

### 示例代码
```python
from scripts.main import DebateOptimizer
import json
import asyncio

# 加载领域模板
with open(".trae/skills/杠精小队/assets/domain_templates.json", "r", encoding="utf-8") as f:
    domain_templates = json.load(f)

# 初始化辩论优化器
optimizer = DebateOptimizer(domain_templates)

# 定义输入
question = "如何评估当前AI行业的投资机会？"
domain = "金融投资"
model_configs = {
    "杠精1号": {"name": "Model1", "api_key": "your_api_key_1"},
    "杠精2号": {"name": "Model2", "api_key": "your_api_key_2"},
    "杠精3号": {"name": "Model3", "api_key": "your_api_key_3"},
    "友好杠精": {"name": "Model4", "api_key": "your_api_key_4"}
}

# 运行辩论
result = asyncio.run(optimizer.run_debate(question, domain, model_configs))

# 处理结果
print(json.dumps(result, ensure_ascii=False, indent=2))
```

## 配置说明

### 模型配置
- **杠精1号**：第一个辩论模型
- **杠精2号**：第二个辩论模型
- **杠精3号**：第三个辩论模型
- **友好杠精**：主持人模型，负责最终总结

每个模型配置需要包含：
- `name`：模型名称
- `api_key`：API密钥
- 其他API相关参数（根据实际模型API要求）

### 领域选择
系统支持以下领域：
- 金融投资
- 股票基金
- AI项目开发
- 热点时事分析
- 数据规律统计
- 艺术设计
- 建筑工程合同
- 工程造价咨询
- 日常提问

## 输出说明

### 标准输出（JSON）
```json
{
  "debate_summary": {
    "consensus_conclusion": "共识结论内容",
    "confidence_score": 85,
    "action_suggestions": ["建议1", "建议2"],
    "key_differences": [
      {
        "topic": "分歧主题",
        "positions": [
          {"debater": "杠精1号", "position": "具体立场"},
          {"debater": "杠精2号", "position": "具体立场"}
        ],
        "reason": "分歧原因"
      }
    ],
    "process_overview": {
      "total_rounds": 4,
      "participants": ["杠精1号", "杠精2号", "杠精3号", "友好杠精"],
      "token_usage": {
        "input": 1200,
        "output": 800,
        "total": 2000
      }
    },
    "consensus_matrix": [[1.0, 0.4, 0.3], [0.4, 1.0, 0.5], [0.3, 0.5, 1.0]]
  }
}
```

### 兜底输出（纯文本）
当JSON解析失败时，返回以下格式：
```
[共识结论]
这里是共识结论内容

[置信度]
85/100

[行动建议]
1. 建议1
2. 建议2

[关键分歧]
分歧主题：XXX
杠精1号：具体立场
杠精2号：具体立场
原因：分歧原因

[过程概览]
总轮数：4
参与者：杠精1号, 杠精2号, 杠精3号, 友好杠精
Token使用：输入1200, 输出800, 总计2000
```

## 注意事项
1. **API密钥安全**：请妥善保管API密钥，避免泄露
2. **Token成本**：系统会在结束后计算Token使用量，请关注成本
3. **模型选择**：建议选择不同类型的模型以获得多样化视角
4. **领域选择**：选择与问题最相关的领域以获得更专业的分析
5. **低置信度处理**：当置信度低于阈值时，系统会自动重新辩论

## 技术实现
- **核心语言**：Python 3.7+
- **主要依赖**：httpx（异步HTTP请求）、pydantic（数据验证）、rich（控制台美化）
- **架构**：模块化设计，支持作为独立应用或集成到AGENT
- **缓存机制**：相同问题的历史摘要缓存至软件关闭

## 扩展和定制
- **添加新领域**：在`domain_templates.json`中添加新的领域模板
- **修改预设指令**：编辑`domain_templates.json`中的指令模板
- **调整参数**：修改`main.py`中的相关参数，如相似度阈值、摘要长度等

## 故障排除
- **API调用失败**：检查API密钥是否正确，网络连接是否正常
- **JSON解析失败**：检查友好杠精的输出格式是否正确
- **性能问题**：考虑使用更高效的模型或减少并行调用数量

## 许可证
本项目采用MIT许可证。