# A/B Test Design

I would test whether a 20% credit limit offer improves contribution per customer without unacceptable increases in risk. The historical segment has 3,108 customers. I randomly split them into two groups of 1,554, using only information available before the intervention. The allocation is a simulation, not a real experiment.

- Control: current policy.
- Treatment: proposed 20% increase offer, after affordability and eligibility review.
- Primary metric: contribution per originally assigned customer over 90 days, including customers who decline.
- Guardrails: defaults, financial losses, complaints, debt stress and customer acceptance.
- Decision: require evidence of higher contribution and acceptable risk, with confidence intervals and predefined stopping criteria. Continue monitoring as needed for delayed outcomes.

A rough sample-size check: assuming 10% 90-day default in both arms, a 2 percentage point noninferiority margin, one-sided 5% significance and 80% power, the normal approximation gives about 2,783 per arm. This is an assumption, not an estimate from the one-month historical outcome. The available sample is too small for that particular design. A real trial also needs a contribution-based power calculation and ethical and risk approval.
