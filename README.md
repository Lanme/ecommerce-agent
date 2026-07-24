# ecommerce-agent

基于 Function Calling 的电商客服 Agent，从零实现一个可扩展的 Agent Framework。

## v0.1
- 初始化 Agent Framework
- 实现 Function Calling
- 新增 Time Tool
- 支持 OpenAI Compatible API

### v0.2（开发中）
- SQLite Repository
- Order Tool
- Logistics Tool

## 项目结构
text
agent/
examples/
llm/
schemas/
tools/
config.py

## 快速开始
python版本：python3.10以上

```bash
pip install -r requirements.txt

python -m examples.test_agent
```