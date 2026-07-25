# 表格

**表格设计**

- users（id、user_id、name、phone、created_at）
- orders（id、order_id、user_id、product_name、price、shipping_fee、free_shipping、order_status、created_at）
- logistics（id、order_id、company、tracking_number、status、location、updated_at）
- refunds（id、refund_id、order_id、reason、refund_type、status、created_at）
- service_tickets（id、ticket_id、ticket_type、related_id、order_id、status、description、created_at）

**表格状态管理**

- orders_status：待付款, 已付款, 退款中, 已完成
- logistics_status：待发货, 已发货, 运输中, 派件中, 已签收, 已拦截
- refunds_status：待审核, 审核通过, 审核拒绝,  等待物流拦截,  等待买家寄回,  退款完成, 退款失败
- service_tickets：
  - ticket_type：退款审核, 物流拦截, 投诉处理, 维修咨询
  - status：待处理, 已完成