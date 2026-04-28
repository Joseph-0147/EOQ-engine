# EOQ Engine

A lightweight Python implementation of the classic **Economic Order Quantity (EOQ)** model for inventory planning.

## Formula

```
EOQ = sqrt((2 * D * S) / H)
```

| Symbol | Meaning |
|--------|---------|
| D | Annual demand |
| S | Ordering cost per order |
| H | Annual holding cost per unit |

## Quick Start

```python
from eoq_engine import calculate_eoq

result = calculate_eoq(
    annual_demand=10_000,       # units per year
    ordering_cost=50,           # cost per order
    holding_cost_per_unit=2.5,  # annual holding cost per unit
    unit_cost=20,               # optional: purchase cost per unit
    lead_time_days=7,           # optional: supplier lead time
    daily_demand=10_000 / 365,  # optional: daily demand for reorder point
    safety_stock=25,            # optional: safety stock buffer
)

print(f"EOQ:              {result['eoq']:.2f} units")
print(f"Orders per year:  {result['orders_per_year']:.2f}")
print(f"Cycle time:       {result['cycle_time_days']:.2f} days")
print(f"Reorder point:    {result['reorder_point']:.2f} units")
print(f"Total annual cost:{result['total_annual_cost']:,.2f}")
```

**Output:**

```
EOQ:              632.46 units
Orders per year:  15.81
Cycle time:       23.09 days
Reorder point:    216.85 units
Total annual cost:201,581.14
```

## Using the Class API

For repeated calculations or finer control, use `EOQEngine` directly:

```python
from eoq_engine import EOQEngine, EOQInputs

inputs = EOQInputs(
    annual_demand=5_000,
    ordering_cost=100,
    holding_cost_per_unit=4.0,
)

engine = EOQEngine(inputs)
print(f"EOQ: {engine.eoq():.2f}")
print(f"Annual ordering cost: {engine.annual_ordering_cost():.2f}")
print(f"Annual holding cost:  {engine.annual_holding_cost():.2f}")
```

## Running the Built-in Demo

```bash
python eoq_engine.py
```
