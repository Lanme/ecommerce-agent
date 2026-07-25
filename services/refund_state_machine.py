class RefundStateMachine:


    transitions = {


        (
            "待审核",
            "审核拒绝"
        ):
            "审核拒绝",



        (
            "待审核",
            "审核通过"
        ):
            "审核通过",



        (
            "审核通过",
            "仅退款"
        ):
            "退款处理中",



        (
            "退款处理中",
            "完成退款"
        ):
            "退款完成",



        (
            "审核通过",
            "运输中"
        ):
            "等待物流拦截",



        (
            "审核通过",
            "已签收"
        ):
            "等待买家寄回",



        (
            "等待物流拦截",
            "拦截成功"
        ):
            "等待买家寄回",



        (
            "等待物流拦截",
            "拦截失败"
        ):
            "等待买家寄回",



        (
            "等待买家寄回",
            "完成退款"
        ):
            "退款完成"

    }


    @classmethod
    def next_state(
        cls,
        current_state,
        event
    ):

        key = (
            current_state,
            event
        )


        return cls.transitions.get(key)