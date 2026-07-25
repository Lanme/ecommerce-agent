# ecommerce-agent

基于 Function Calling 的电商客服 Agent，从零实现一个可扩展的 Agent Framework。

## v0.1
- 初始化 Agent Framework
- 实现 Function Calling
- 新增 Time Tool
- 支持 OpenAI Compatible API

## v0.2

手撕：

- SQLite Repository

  - users
  - orders
  - logistics
  - refunds
  - service_tickets
- tool
  - Order Tool
  - Logistics Tool
  - Refund Tool

Agent处理：

```
用户
 |
参数提取
 |
LLM
 |
Agent
 |
+ 查询订单
+ 查询物流
+ 创建退款申请
+ 创建人工审核任务
+ 人工审核
+ 创建物流拦截任务
+ 更新订单状态

结束
```

退款流程：

```
                  创建退款申请、物流拦截申请
                  		|
						▼
					  订单状态
		  ┌─────────────┴─┐───────────────┐
     	退款中              已完成         已付款
     	  |					|				|
     	  ▼					▼				▼
    告知用户耐心等待      跳转人工客服   收集退款原因、退货退款方式、提交退款申请         
    										|
                                            ▼
                                       人工客服待审核
                                            |
                              ┌─────────────┴─────────────┐
                              ▼                           ▼
                          审核拒绝                       审核通过
                              |                            |
                              ▼                       根据退款类型
                        等待进一步沟通                       |
                                                ┌─────────────────────┐
                                                ▼                     ▼
                                              仅退款               退货退款
                                                |                     |
                                                ▼                     ▼
                                            退款中/已完成      	  确认动作
                                                             ┌──────┴──────┐
                                                              ▼             ▼
                                                        等待物流拦截   等待买家寄回
```

第一个问题：确定智能客服的范围是什么样的，先围绕着最经常出现的业务场景来解决，再逐步扩宽到其他Agent，不能一口吃成胖子。

第二个问题：理解业务流程，设计各个表格，做好表格之间的外键关联、数据输入约束、统一格式。

第三个问题：什么时候应该用上状态机，什么时候可以用LLM来判断

- 为什么退款流程不能完全交给 LLM？
  - LLM可能跳过：人工审核、物流拦截、状态更新，因为 LLM 本质是概率模型，它知道“通常怎么做”，但不保证严格遵守业务规则。
- 状态机作用是什么？
  - 它相当于业务护栏。
-  LLM 做什么？
  - 意图理解、路径规划、信息收集、调用工具

第四个问题：AgentState维护

- 维护目的：根据每一轮对话和调用工具，提取State信息，不会出现用户前面问了，后面模型再问一遍的情况

## v0.3

加入RAG


## 快速开始
python版本：python3.10以上

```bash
pip install -r requirements.txt

python -m examples.test_agent
```