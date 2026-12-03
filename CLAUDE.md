# Duty Buddy: permanent rules

These rules never change. The design may change, the logic may not.

1. **Bottle is a bottle, glass is a glass.** A bottle (BT) sale takes whole bottles off stock. A glass (GL) sale takes glasses: one glass is 1/glassesPer(it) of a bottle (0.2 for 150 ml in 750 ml), kept as open glasses. 5 glasses sold = 1 bottle. Stock shows as 5, 5.2, 5.4 ...
   - Every sales card (photo plan card, Micros card, typed sales) must show GLASS or BOTTLE per line and apply it accordingly.
   - Code: `stockPlanApply`, `doChange0` (`sellGlasses`), Micros card (`l.gl`).
   - Guard test: `tests/glass-rule.py`. Run it before every release that touches sales or stock.
