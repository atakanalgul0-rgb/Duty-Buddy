# Duty Buddy: permanent rules

These rules never change. The design may change, the logic may not.

1. **Bottle is a bottle, glass is a glass.** A bottle (BT) sale takes whole bottles off stock. A glass (GL) sale takes glasses: one glass is 1/glassesPer(it) of a bottle, kept as open glasses. The glass size depends on the wine type (`DEFAULT_ML`, or the wine's own `gml`), never a fixed 5:
   - Red, White, Rosé: 150 ml = **5 glasses per bottle** (each glass 0.2): stock 5, 5.2, 5.4 ...
   - Sparkling: 125 ml = **6 glasses per bottle**.
   - Sweet and Fortified (dessert): 75 ml = **10 glasses per bottle** (each glass 0.1).
   - Sake 90 ml. A wine with its own glass size (`gml`) uses that.
   - Never hard-code 5 anywhere; always use `glassesPer(c,it)`.
   - Every sales card (photo plan card, Micros card, typed sales) must show GLASS or BOTTLE per line and apply it accordingly.
   - Code: `stockPlanApply`, `doChange0` (`sellGlasses`), Micros card (`l.gl`).
   - Guard test: `tests/glass-rule.py`. Run it before every release that touches sales or stock.

2. **A typed stock command is always a stock command.** "Wine name x 1 sold", "sold 2 Wine", "Wine sold", "Wine x 3 add to stock", "Wine x 3 received" typed to Sofia must always produce the stock change card. It must never turn into a sales report, a question or a search. Real reports need an explicit cue (report, summary, list, show, last week/month, a date range). The check sits in `respondInner` before every report handler (`handleRx`, `handleWrep`, `handlePrep`).
   - Guard test: `tests/typed-sold.py`. Run it before every release that touches typed commands, reports or matching.

3. **Transfer is between outlets, never between shelves.** "Wine x 2 transfer" (also "transfer 2 Wine", with or without "from X to Y") typed to Sofia must always open a card in the chat that shows the matched wine, the bottle count, and asks **FROM which outlet** and **TO which outlet** (Atlantis The Royal venues incl. The Royal Tearoom, Elements, The Garden Bar, Adrian's Kitchen, La Mar by Gastón Acurio; Atlantis The Palm; Central stores). Save is blocked until both outlets are chosen and different. It saves a record in Omar's Transfers list (`trfParse`, `trfMsg`, `trfSave`). Moving bottles between cellar shelves is a different feature (`celMoveSheet`) and must never be triggered by the word "transfer".
   - Guard test: `tests/transfer-rule.py`.

4. **Every outlet is two outlets: restaurant and bar.** Each outlet exists as "X" and "X Bar" (Ling Ling and Ling Ling Bar, Ariana's Persian Kitchen and Ariana's Persian Kitchen Bar, ...) because they transfer separately. Names that are already a bar, lounge or store (The Garden Bar, Main Store) stay single. The outlet list lives in `TR_BASE` / `TR_OUT`; saved lists are migrated in `trS` (outlet numbers and custom outlets are kept).
5. **Every saved transfer has a transfer paper.** A saved transfer always offers Create PDF, Print and Save PDF (`trPaperOpen`, `trPdf`, `trAct`) in the chat card, in Omar's Transfers detail and in Settings > Transfers (wine on the left, date on the right; the wine is the first line). The paper copies the Atlantis "Internal Requisition" layout: Report ID, Bus Unit (from outlet number and name), Ship to (to outlet number), Description (to outlet name), Requester, Item Id, Item Desc, Released Qty, UOM, Due Date, Outlet Order No. Outlet numbers are typed in Omar > Transfers > Outlets and printed on the paper.

6. **Stock (inventory) changes only through four things:** sold (typed, photo or Micros sales), add to stock (delivery, received, a new wine added), transfer (out of or into Ling Ling / Ling Ling Bar; stock of other outlets is never tracked, so transfers between other outlets are only recorded), and a month-end count (Excel import, or a count list as photo/PDF; the integrated main Excel count is the truth). Nothing else may change a stock number: typed "change stock to", wine-page Count, the glass-edit card quantity and the off-menu count box are locked (`chgApply` qty returns an error).
   - The cellar (shelves, shelf 1, shelf 2, EuroCave, Swisscave, fridges) only shows where the stock numbers sit. Moving, putting on a shelf, "+" or "−" on a shelf and saving a shelf count never change stock (`celApply` is hard-wired to `stock=false`). "+" or "Put on a shelf" beyond the unplaced stock is refused with a "Problem:" message (`celProblem`); the shelves can never hold more than the stock list.
   - Guard test: `tests/inventory-rule.py`.

7. **Par level = the most bottles we want in stock (`it.pmax`).** Set in Sofia > Records > Par level (`MODS.parlevel`). Smart order (`smartSug`) lists every wine whose stock is below its par and suggests par − stock − what is already on order (`ordWait`). Setting a par never changes stock. The old "low stock" minimum (`it.par`) is a different, separate number. Order PDF (`orderPdf`): wine name (menu name, else stock name) in bold, with small grey "Stock code · stock name" underneath, plus in stock / par / order columns.
   - Par is tied to stock: whenever a stock number changes (sold, add to stock, transfer, count import) and a wine with a par ends below it, Sofia posts "X: 5 left, par 6. Order 1?" with an Open Smart order button (`parCheck`, called from `save`; remembered in `c.parSeen`; wines whose waiting orders already cover the gap are skipped). Setting a par alone never alerts. Par applies to every stock wine, menu or off menu. The Par level page is ordered like the stock list (On the menu by type, then Off menu by type) with counters Low wine / Zero · 86 / Par set on top.

8. **A backup must be able to leave the phone without a file download.** Settings > Backup always offers "Copy backup as text" (`openXfer`, `packData`/`unpackData`/`applyPacked`), because on some phones (HarmonyOS ArkWeb) a ZIP download writes no file. The text includes the change log. `bkNag` reminds after 3 days without a backup. `sw.js` must never be empty.
   - Guard test: `tests/backup-text.py`.

9. **Event menus export as four things only:** Food menu, Food menu with price, Beverage menu, Beverage menu with price (`emExport`, `emPreview`, `emDoc`, `emPdf`). Without price there is no price on the paper; with price there is. Allergens are letters under each dish. The PDF is made straight away, a round download button (bottom right) saves it as "<name> <date> <time>.pdf". The cost field stays in the data (`cost`, `o.cost`) but there is no cost choice on screen until the person asks for it. Prices and allergens of the chef menu come from `MENU26_*` (`cmUpd26`).
   - Guard test: `tests/event-menu.py`.

10. **Wine list = the printed menu layout.** Typed "wine list", "wine list with stock", "wine list with cost", "wine list with stock and cost" in Sofia gives the Oct 2026 wine menu (`WL26`, same sizes, fonts and positions as the printed menu, no by-the-glass page, 9 pages, Helvetica only). Stock goes left of the year, cost in brackets right of the price (empty brackets when no cost), date top right, all black. Only wines linked to a stock code (`WL26` col 7, confidence High) show a number, others a dash; stock codes and Micros codes are NOT on the list yet (`wlOpt.k`). Code: `wlOpt`, `wlCmd`, `wlRows`, `wlHtml`, `wlPdf`, `wlPreview`. Guard test: `tests/wine-list.py`.
