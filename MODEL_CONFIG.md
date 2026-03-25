# 模型配置说明

## 配置文件位置
`scripts/model_config.json`

## 配置格式

```json
{
  "models": {
    "杠精 1 号": {
      "api_key": "your_deepseek_api_key_1",
      "base_url": "https://api.deepseek.com",
      "model_name": "deepseek-chat"
    },
    "杠精 2 号": {
      "api_key": "your_deepseek_api_key_2",
      "base_url": "https://api.deepseek.com",
      "model_name": "deepseek-chat"
    },
    "杠精 3 号": {
      "api_key": "your_deepseek_api_key_3",
      "base_url": "https://api.deepseek.com",
      "model_name": "deepseek-chat"
    },
    "友好杠精": {
      "api_key": "your_deepseek_api_key_4",
      "base_url": "https://api.deepseek.com",
      "model_name": "deepseek-chat"
    }
  }
}
```

## 配置说明

### 字段说明
- `api_key`: API 密钥（必填）
- `base_url`: API 基础地址（必填）
- `model_name`: 模型名称（必填）

### 4 个模型说明
1. **杠精 1 号** - 宏观策略师
2. **杠精 2 号** - 行为金融研究者
3. **杠精 3 号** - 量化专家
4. **友好杠精** - 主持人

## 使用步骤

### 1. 编辑配置文件
打开 `scripts/model_config.json`，将 `your_deepseek_api_key_X` 替换为你的真实 API 密钥

### 2. 运行脚本
```bash
python scripts/main.py
```

### 3. 自动加载配置
脚本会自动读取 `model_config.json` 中的配置，无需手动填写

## API 格式

使用 OpenAI 格式的接口调用 DeepSeek API：

```python
from openai import OpenAI

client = OpenAI(
    api_key="your_api_key",
    base_url="https://api.deepseek.com"
)

response = client.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {"role": "system", "content": "You are a helpful assistant"},
        {"role": "user", "content": "你的问题"},
    ],
    stream=False
)

print(response.choices[0].message.content)
```

## 获取 API 密钥

访问 DeepSeek 官网注册：https://platform.deepseek.com/

## 注意事项

1. **不要提交配置文件到 Git**
   - 将 `model_config.json` 添加到 `.gitignore`

2. **API 密钥安全**
   - 不要泄露 API 密钥
   - 定期轮换密钥

3. **配置验证**
   - 运行前检查配置文件格式是否正确
   - 确保 4 个模型都已配置

4. **错误处理**
   - 如果 API 调用失败，会显示错误信息
   - 检查网络连接和 API 密钥是否正确
