from dataclasses import dataclass
from typing import Optional


@dataclass
class RefundState:

    order_id: Optional[str] = None

    refund_reason: Optional[str] = None

    refund_type: Optional[str] = None

    order_status: Optional[str] = None

    logistics_status: Optional[str] = None