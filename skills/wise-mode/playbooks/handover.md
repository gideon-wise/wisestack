### Handover. "Render-ready, hand-off ready, honest."

1. Final snapshot. Run `tagged`, `layers`, `nurbs_only`, `render_ready`.
2. For rendering (D5, Enscape, V-Ray): follow `../../render-ready/SKILL.md`. Test one material at a known size before the full export.
3. For BIM: map `wise.role` to categories (slab → Floor, wall → Wall, opening → Window or Door, mass → Mass). Export IFC through the person's route (Rhino.Inside.Revit, VisualARQ, or IFC export plugin). List anything that has no category.
4. Write the report with `wise_report`. Read it. Add the limits (`what-it-cant-do`) that only you know about this run.
5. Checkpoint the final file. Never save over the person's file. Tell them where the checkpoint and the report are.
