"""EOQ engine for inventory planning.

This module implements the classic Economic Order Quantity model:

    EOQ = sqrt((2 * D * S) / H)

Where:
    D = annual demand
    S = ordering cost per order
    H = annual holding cost per unit

The engine also provides related inventory metrics such as:
    - number of orders per year
    - order cycle time
    - reorder point
    - annual cost breakdown

The implementation is intentionally lightweight so it can be used in an
assignment, notebook, or a small command-line workflow.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from math import sqrt
from typing import Optional


@dataclass(frozen=True)
class EOQInputs:
    """Inputs required to evaluate the EOQ model.

    Attributes:
        annual_demand: Annual demand for the item (D).
        ordering_cost: Cost of placing one order (S).
        holding_cost_per_unit: Annual holding cost per unit (H).
        unit_cost: Optional unit purchase cost used for cost breakdowns.
        lead_time_days: Optional lead time in days, used for reorder point.
        daily_demand: Optional daily demand, used for reorder point.
        safety_stock: Optional safety stock level, used for reorder point.
    """

    annual_demand: float
    ordering_cost: float
    holding_cost_per_unit: float
    unit_cost: Optional[float] = None
    lead_time_days: Optional[float] = None
    daily_demand: Optional[float] = None
    safety_stock: float = 0.0


class EOQEngine:
    """Compute EOQ and supporting inventory metrics."""

    def __init__(self, inputs: EOQInputs):
        self.inputs = inputs
        self._validate_inputs()

    def _validate_inputs(self) -> None:
        if self.inputs.annual_demand <= 0:
            raise ValueError("annual_demand must be greater than 0")
        if self.inputs.ordering_cost <= 0:
            raise ValueError("ordering_cost must be greater than 0")
        if self.inputs.holding_cost_per_unit <= 0:
            raise ValueError("holding_cost_per_unit must be greater than 0")
        if self.inputs.unit_cost is not None and self.inputs.unit_cost < 0:
            raise ValueError("unit_cost cannot be negative")
        if self.inputs.lead_time_days is not None and self.inputs.lead_time_days < 0:
            raise ValueError("lead_time_days cannot be negative")
        if self.inputs.daily_demand is not None and self.inputs.daily_demand < 0:
            raise ValueError("daily_demand cannot be negative")
        if self.inputs.safety_stock < 0:
            raise ValueError("safety_stock cannot be negative")

    def eoq(self) -> float:
        """Return the economic order quantity."""
        d = self.inputs.annual_demand
        s = self.inputs.ordering_cost
        h = self.inputs.holding_cost_per_unit
        return sqrt((2.0 * d * s) / h)

    def orders_per_year(self) -> float:
        """Return how many orders should be placed per year."""
        return self.inputs.annual_demand / self.eoq()

    def cycle_time_days(self, working_days_per_year: float = 365.0) -> float:
        """Return the average time between orders in days."""
        if working_days_per_year <= 0:
            raise ValueError("working_days_per_year must be greater than 0")
        return working_days_per_year / self.orders_per_year()

    def reorder_point(self) -> Optional[float]:
        """Return the reorder point if demand and lead time are available."""
        if self.inputs.daily_demand is None or self.inputs.lead_time_days is None:
            return None
        return (self.inputs.daily_demand * self.inputs.lead_time_days) + self.inputs.safety_stock

    def annual_ordering_cost(self) -> float:
        """Annual ordering cost at EOQ."""
        return self.orders_per_year() * self.inputs.ordering_cost

    def annual_holding_cost(self) -> float:
        """Annual holding cost at EOQ."""
        return (self.eoq() / 2.0) * self.inputs.holding_cost_per_unit

    def annual_purchase_cost(self) -> Optional[float]:
        """Annual purchase cost, if unit cost is provided."""
        if self.inputs.unit_cost is None:
            return None
        return self.inputs.annual_demand * self.inputs.unit_cost

    def total_annual_cost(self) -> float:
        """Total annual inventory cost at EOQ.

        This includes ordering and holding costs, plus purchase cost if known.
        """
        total = self.annual_ordering_cost() + self.annual_holding_cost()
        purchase_cost = self.annual_purchase_cost()
        if purchase_cost is not None:
            total += purchase_cost
        return total

    def summary(self) -> dict:
        """Return a dictionary summary of all key EOQ metrics."""
        data = asdict(self.inputs)
        data.update(
            {
                "eoq": self.eoq(),
                "orders_per_year": self.orders_per_year(),
                "cycle_time_days": self.cycle_time_days(),
                "reorder_point": self.reorder_point(),
                "annual_ordering_cost": self.annual_ordering_cost(),
                "annual_holding_cost": self.annual_holding_cost(),
                "annual_purchase_cost": self.annual_purchase_cost(),
                "total_annual_cost": self.total_annual_cost(),
            }
        )
        return data


def calculate_eoq(
    annual_demand: float,
    ordering_cost: float,
    holding_cost_per_unit: float,
    unit_cost: Optional[float] = None,
    lead_time_days: Optional[float] = None,
    daily_demand: Optional[float] = None,
    safety_stock: float = 0.0,
) -> dict:
    """Convenience function for quick EOQ calculations."""
    engine = EOQEngine(
        EOQInputs(
            annual_demand=annual_demand,
            ordering_cost=ordering_cost,
            holding_cost_per_unit=holding_cost_per_unit,
            unit_cost=unit_cost,
            lead_time_days=lead_time_days,
            daily_demand=daily_demand,
            safety_stock=safety_stock,
        )
    )
    return engine.summary()


def _format_value(value: Optional[float]) -> str:
    if value is None:
        return "N/A"
    return f"{value:,.2f}"


def main() -> None:
    """Run a sample EOQ scenario."""
    inputs = EOQInputs(
        annual_demand=10_000,
        ordering_cost=50,
        holding_cost_per_unit=2.5,
        unit_cost=20,
        lead_time_days=7,
        daily_demand=10_000 / 365.0,
        safety_stock=25,
    )

    engine = EOQEngine(inputs)
    result = engine.summary()

    print("EOQ Engine Results")
    print("==================")
    print(f"Annual demand (D): {inputs.annual_demand:,.2f}")
    print(f"Ordering cost (S): {inputs.ordering_cost:,.2f}")
    print(f"Holding cost per unit (H): {inputs.holding_cost_per_unit:,.2f}")
    print(f"EOQ: {result['eoq']:,.2f}")
    print(f"Orders per year: {result['orders_per_year']:,.2f}")
    print(f"Cycle time (days): {result['cycle_time_days']:,.2f}")
    print(f"Reorder point: {_format_value(result['reorder_point'])}")
    print(f"Annual ordering cost: {result['annual_ordering_cost']:,.2f}")
    print(f"Annual holding cost: {result['annual_holding_cost']:,.2f}")
    print(f"Annual purchase cost: {_format_value(result['annual_purchase_cost'])}")
    print(f"Total annual cost: {result['total_annual_cost']:,.2f}")


if __name__ == "__main__":
    main()