# Decisions

## Q1 - What happens if the settled amount is higher than the available balance?

- **Chosen:** Release the pending hold for the same `reference` first. Then check if `available_balance` would drop below `0`. If it would, reject the transaction (`400`). Old pending items become `superseded`.
- **Rejected:** Letting `available_balance` go below `0` (overdraft).
- **Why:** A newcomer account should never go below zero. Releasing the matching hold first handles normal settlement changes. Still blocking low funds keeps the balance clear and safe.
