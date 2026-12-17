# What I would build differently, and what I would not build (draft: rewrite in your own words)

## Build differently

The first change would be confirmation. Today the operator sets one flag before the run, and it approves any irreversible action the planner chooses. A better design pauses at the refund, shows the order, amount and policy article, and waits for approval of that exact action. The approval would be stored in the audit chain with the approver's identity.

The second change is the evaluation set. I wrote the cases while I wrote the code, so they reflect what I already had in mind. I would ask other people for requests, keep a held-out set that I never read while tuning, and include typos, several languages, long complaints and requests that change their mind halfway. I would also judge answers on meaning and on state changes rather than on substrings, because a correct reply can use different words and a wrong reply can contain the right ones.

Third, the planner comparison. The offline planner made the tests fast and repeatable, which helped with the controls, but it cannot show how a model behaves. I would run the real model from the first day, record its responses, and replay them in continuous integration. That keeps tests cheap while staying close to real behaviour.

Fourth, storage. JSON files are easy to inspect but two simultaneous requests can overwrite each other, which could allow a double refund or break the audit chain. A database with transactions and a unique constraint on refunds would remove that class of fault. I would also anchor the latest audit hash somewhere outside the machine, since a chain alone cannot show that its newest lines were deleted.

Finally, the timeout. A thread that times out keeps running. For a real payment service I would use an idempotency key and check the status before doing anything else.

## Not build at all

I would not build an autonomous refund for large amounts. The policy limit already blocks refunds above 500 dollars, and I would keep a person there permanently, because the saving is small and one wrong payment is expensive.

I would not add several cooperating agents. The task has four tools and short chains, so handoffs would add latency, cost and new failure points without a measured benefit.

I would not build long-term memory of customer conversations. Remembering the last order helps a follow-up question, but keeping free text about people creates privacy obligations that this project does not need.

I would not use a language model for the eligibility decision. Dates, amounts and status are exact values, and ordinary code checks them correctly every time. The model is useful for understanding what a person wants and explaining the outcome, not for deciding whether money moves.

I would also not expose the web front end with refund rights. It has no login, so it stays read-only and local. Adding authentication properly is its own project, and a half-built version would be worse than none.

In short, I would keep the system small, keep the rules in code, and spend the saved effort on better evidence about how it behaves with people it has not seen.
