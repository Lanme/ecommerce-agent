# 表格

**表格设计**

- users（id、user_id、name、phone、created_at）
- orders（id、order_id、user_id、product_name、price、shipping_fee、free_shipping、order_status、created_at）
- logistics（id、order_id、company、tracking_number、status、location、updated_at）
- refunds（id、refund_id、order_id、reason、refund_type、status、created_at）
- service_tickets（id、ticket_id、ticket_type、related_id、order_id、status、created_at）

**表格状态管理**

- orders_status：待付款, 已付款, 退款中, 已完成
- logistics_status：待发货, 已发货, 运输中, 派件中, 已签收, 已拦截
- refunds_status：待审核, 审核通过, 审核拒绝,  等待物流拦截,  等待买家寄回,  退款完成, 退款失败
- service_tickets：
  - ticket_type：退款审核, 物流拦截, 投诉处理, 维修咨询
  - status：待处理, 已完成

# 流程

#### 第一步：初始化（当前用户刚发一条新消息）

当用户输入新消息时，`current_turn_messages` 里面有：

1. `SYSTEM`: 全局系统提示词 (`system_prompt`)
2. `SYSTEM`: 结构化状态提示词 (`state_prompt`)
3. `chat_history`: **过去 N 轮完整的对话历史**
   - 例如：`[USER("查下 order_1"), ASSISTANT("订单状态为已发货")]`
4. **加上最新的** `USER`: 当前用户的输入（如：“退货退款，买多了”）

#### 第二步：进入 Tool 循环（最多 5 轮）

如果 LLM 决定调用工具（例如 `get_order`），`current_turn_messages` 会**依次追加**：

1. **追加** `ASSISTANT` (带有 `tool_calls` 参数)
2. **追加** `TOOL` (包含工具执行后返回的 JSON 结果)

如果有多次工具调用（例如先查订单，再查物流），这个列表就会**继续追加** `ASSISTANT(tool_calls)` $\rightarrow$ `TOOL` $\rightarrow$ `ASSISTANT(tool_calls)` $\rightarrow$ `TOOL`。

#### 第三步：循环结束（LLM 给出最终文本）

当 LLM 拿到所有工具结果，终于输出最终文本（例如：“已为您提交退款申请，单号是 XXX”）时：

1. **返回给用户**：把这段最终文本返回给前端/用户。
2. **更新长期记忆 `chat_history`**：
   - 将当前轮的 `USER("退货退款，买多了")` 和最终的 `ASSISTANT("已为您提交退款申请...")` **压入 `chat_history`**。
3. **销毁临时列表**：`current_turn_messages` 任务完成，随请求结束被 Python 垃圾回收。中间那堆膨胀的 `ASSISTANT(tool_calls)` 和 `TOOL` 消息就被扔掉了。

