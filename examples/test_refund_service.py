from repositories.refund_repository import RefundRepository
from services.refund_service import RefundService


def main():

    refund_repo = RefundRepository()

    service = RefundService()


    # 1. 创建一条退款申请

    result = refund_repo.create_refund(
        refund_id="refund_test_001",
        order_id="order_001",
        reason="不想要了",
        refund_type="return"
    )

    print("创建退款:")
    print(result)



    # 2. 查询当前状态

    refund = refund_repo.get_refund_by_id(
        "refund_test_001"
    )

    print("\n审核前:")
    print(refund)



    # 3. 模拟人工审核通过

    approve_result = service.approve_refund(
        "refund_test_001"
    )

    print("\n审核结果:")
    print(approve_result)



    # 4. 再查询

    refund = refund_repo.get_refund_by_id(
        "refund_test_001"
    )

    print("\n审核后:")
    print(refund)



if __name__ == "__main__":
    main()