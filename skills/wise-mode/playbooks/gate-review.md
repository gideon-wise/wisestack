### Gate review. "The person decides. You bring the evidence."

1. Run the stage's checks on a fresh snapshot. All PASS, or stop here and fix.
2. Capture the gate's named views. Run `wise_compare` against references and make overlays.
3. Ask `wise-critic` to review the captures as an architect, worst problem first, at most 5 points. Keep its points separate from the measured checks.
4. Present, in this order: the stage verdict table, every assumption made in this stage with its basis, the overlay images, the critic's points, and what the checks do not test.
5. Ask for one decision: approve, or change named parameters. Do not ask open questions.
6. Only the person approves. Log their words as an `approval` row with `wise_ledger_add`, quoting them. Without it, the next stage does not start.
