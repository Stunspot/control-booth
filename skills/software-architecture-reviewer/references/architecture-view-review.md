# Review derived Architecture Views

Review a view as a representation of the supplied Architecture Case, not as an independent architecture. Confirm that its stated audience and decision are real, every displayed node and handoff has a cited Case source, role color is not used as evidence, and proposed/implemented/verified states remain explicit. Check that it does not hide a material state owner, authority gate, failure path, recovery path, or unresolved dependency required for the claimed decision.

A faithful compact view may omit detail while pointing back to it. A misleading or untraceable view is a design ambiguity or acceptance gap in representation; it does not silently alter the underlying architecture. Do not treat visual polish, a renderer pass, or a static diagram as runtime evidence.

Distinguish shape-only validation from an explicit exact-Case binding check. Require the supplied Case bytes when custody is part of the claim; compare the digest and resolve anchors, then independently inspect whether their content supports the depicted semantics. Missing or inferred interface types and actor roles retain that uncertainty even when the source record is marked verified.
