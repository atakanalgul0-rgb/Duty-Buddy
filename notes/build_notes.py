# Builds notes/Duty_Buddy_Notes.xlsx. Edit the lists below, run: python3 notes/build_notes.py, then recalc.
import re, datetime
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
F='Arial'; DARK='0E4F4B'
fill=lambda c: PatternFill('solid',fgColor=c)
BD=Border(*(Side(style='thin',color='D9D2C5'),)*4)
UPDATED=datetime.date.today().isoformat()
wb=Workbook()
def sheet(name,title,sub,heads,widths,rows,fills=None,first=False):
    ws=wb.active if first else wb.create_sheet()
    ws.title=name
    ws['A1']=title; ws['A1'].font=Font(name=F,size=15,bold=True,color=DARK)
    ws['A2']=sub; ws['A2'].font=Font(name=F,size=10,color='5F6B68')
    for i,h in enumerate(heads,1):
        c=ws.cell(row=4,column=i,value=h); c.font=Font(name=F,bold=True,color='FFFFFF',size=10); c.fill=fill(DARK); c.border=BD; c.alignment=Alignment(wrap_text=True,vertical='center')
    for i,w in enumerate(widths,1): ws.column_dimensions[get_column_letter(i)].width=w
    for n,r in enumerate(rows,5):
        mx=1
        for j,v in enumerate(r,1):
            c=ws.cell(row=n,column=j,value=v); c.font=Font(name=F,size=10); c.border=BD; c.alignment=Alignment(wrap_text=True,vertical='top')
            mx=max(mx,sum(max(1,-(-len(x)//int(widths[j-1]*1.05))) for x in str(v or '').split('\n')))
            if fills and j in fills and v in fills[j]: c.fill=fill(fills[j][v]); c.font=Font(name=F,size=10,bold=True)
        ws.row_dimensions[n].height=min(300,13.5*mx+4)
    ws.freeze_panes='A5'; ws.sheet_view.showGridLines=False
    if rows: ws.auto_filter.ref=f'A4:{get_column_letter(len(heads))}{4+len(rows)}'
    return ws
ST={'Next':'FCE7B8','Planned':'D8E1F5','Waiting for you':'F6D5D5','Done':'CFEBDC','Idea':'EFECE6'}

# ---------------- Read me
rm=wb.active; rm.title='Read me'
lines=[('Duty Buddy notes',True),(f'Last updated: {UPDATED}',False),('',False),
('What this file is',True),
('A compact, always-current memory of what we decided, what is done and what is next, so nothing is forgotten between sessions. Say "apply it" about any row or spec and the work starts straight from here, without asking again.',False),
('',False),('Sheets',True),
('Backlog: every task with status, what it needs from you and how we know it works.',False),
('Beverage spec: the agreed logic for bar inventory, pre-batch, recipes and typing.',False),
('Month-end and recount: who counts, what gets locked, what is sent automatically.',False),
('Staff and access: who sees and changes what; hiring every position of the tree.',False),
('Hire titles: every position of the management tree, to become hire titles with job descriptions.',False),
('Worked example: live formulas for the Negroni batch and the sangria case (change the blue cells).',False),
('Waiting for you: files and numbers I need from you.',False),
('Open questions: small decisions that change how it is built.',False),
('Done log: what was finished and when.',False),
('',False),('Status colours',True),
('Next = start here. Planned = agreed, not started. Waiting for you = blocked on something you send. Done. Idea = mentioned, not decided.',False),
('',False),('Rule for me',True),
('Every message of yours that adds a decision is written into this file the same day. The permanent rules stay in CLAUDE.md; when a spec here is built, it becomes a numbered rule there and a guard test.',False)]
for i,(t,b) in enumerate(lines,1):
    c=rm.cell(row=i,column=1,value=t); c.font=Font(name=F,size=(15 if i==1 else 11 if b else 10),bold=b,color=(DARK if b else '000000')); c.alignment=Alignment(wrap_text=True,vertical='top')
rm.column_dimensions['A'].width=120; rm.sheet_view.showGridLines=False
for i in (5,): rm.row_dimensions[i].height=42
rm.row_dimensions[len(lines)].height=42

# ---------------- Backlog
B=[
('B01','Beverage','Bar inventory page "Inventory counting" in the Bar Manager profile: sections Storage, Pre-batch, Fruit & vegetables, Dry goods, Soft drinks, Equipment & glassware (same look as the wine cellar: places with a typed number next to each item).','Next','1','-','-','6, 23, 24, 32, 45','Page opens, items placed in places, number typed, stock unchanged, "+" beyond unplaced stock refused.'),
('B02','Beverage','Units for bar and kitchen items: litres (default), ml, kg, g, bottles, pieces. Each product knows its bottle size (0.7 / 0.75 / 1 L). Typed numbers understand "3 l", "3L", "0.8 litre", "800 ml".','Next','1','-','-','1 (wine glass rule stays for wine)','Typed amounts parse in all spellings; conversions exact.'),
('B03','Beverage','Cocktail recipe book (Private area of Head Bartender and Bar Manager): add a cocktail, edit its recipe in ml / cl, serve size = sum of parts, link Micros code for sales. Existing classics and signatures are loaded, new ones can be added.','Planned','2','B02','The list of our signature cocktails and recipes (I will not invent them).','6, 15','Recipe saved; serve volume and ingredients shown; edits logged.'),
('B04','Beverage','Pre-batch card: typing "free batch" / "pre-batch" makes the assistant ask "What did you prepare today?" and open a list. Each row = search (cocktails only) + amount (litres or serves). "+" adds a row. Typed lines like "Negroni 3 l", "Negroni3l", "3 litre negroni", "Negroni - 3" all work; name is fuzzy matched and confirmed on the card before saving.','Planned','2','B02, B03','-','2, 35 (same card-first idea)','Card first, never saves by itself; all spellings parse; wrong name is offered as a choice.'),
('B05','Beverage','Pre-batch stock rule: making a batch does NOT take ingredients out of stock (they are still in the building); selling a serve takes 1 serve of every ingredient out by recipe. Counting a batch in litres converts back to ingredient equivalents. See Beverage spec and Worked example.','Planned','2','B03, B04','-','6','Worked-example numbers reproduced by a guard test.'),
('B06','Beverage','Photo reading for bar stock (spirits, tequila, gin, fruit) like the wine photo: items are matched and shown on a card, then placed.','Planned','3','B01','-','6','Photo card never changes stock by itself.'),
('B07','Beverage','Head Bartender as a new hired title: own assistant, own bar inventory, makes pre-batches, counts the bar.','Planned','2','C01','-','11, 40, 43','Hire sheet offers the title; page shows his own data.'),
('B08','Beverage','Cocktail sales deduct ingredients by recipe (Micros card for the bar, like the wine card but by recipe).','Planned','3','B03, outlet Micros codes for cocktails','Micros codes / names of cocktails','1, 6, 15','Selling 1 Negroni takes 30 ml of each ingredient; guard test.'),
('M01','Month-end','Count finished = file locked for the counter forever (no edit, no delete), saved in the unit\'s own database as the monthly count, PDF made at once.','Planned','1','B01','-','6, 23','After "finished" nothing in that count can change for the counter; locked flag and timestamp.'),
('M02','Month-end','Auto-send: the moment a unit finishes, the file goes to the Bar Manager\'s counting inbox and a message appears on your phone from the Bar Manager assistant with the PDF: "Month-end count finished. Shall I make the recount list?"','Planned','1','M01','Decision on phone push (see Open questions)','16 (admin inbox style)','Message with PDF arrives in the Bar Manager chat within seconds of finishing.'),
('M03','Month-end','Bar Manager holds every count and every recount; combines counts with wastage, transfers, spoilage, sales/consumption into one record per month.','Planned','2','M01','-','35, 11','Monthly record lists each source with totals.'),
('M04','Month-end','Recount list: every difference, even 1 ml or 1 unit, becomes a recount line (tolerance default 0). Sent automatically to the Head Sommelier or Head Bartender concerned. Results come back; loop until closed.','Planned','2','M03','-','6, 23','1 ml difference creates a line; recount sent to right person; closing needs a reason or a match.'),
('M05','Month-end','Month report: stock on hand, end-of-inventory cost, missing items with value, wastage, transfers; PDF.','Planned','3','M03','Costs per bottle already come from the match sheet (rule 15)','27','Totals tie to the counts; PDF.'),
('S01','Staff','Hire sheet gets a section per division of the tree (Kitchen, Stewarding, Restaurant, Bar & Beverage, Banquet & Events, In-Room Dining, F&B Control, Rooms, Finance, HR, Engineering, Security, IT, Sales). Every position of the tree is a hire title; each hired person has an own page and assistant.','Planned','2','C01','-','40, 43','Hire list shows all titles grouped by division; hired ones appear in team and @ list.'),
('S02','Staff','Job description inside each hired person\'s page: purpose, duties, KPIs, reports, from the Excel (38 positions, then the rest). Assistants (sub-positions) get their own shorter duties; top line shows who they report to.','Planned','3','S01','Finish job descriptions for all tree positions (about 120 more)','-','Page shows duties and what he monitors; not editable by CRO.'),
('S03','Staff','Team view: a manager can open the data of the people under him (Bar Manager sees Head Sommelier and Head Bartender: stock, sales, cost, counts) side by side, read only, never summed or copied.','Planned','2','C01, decision on rule 11','Confirm the reading in Open questions','11 needs a written amendment','Bar Manager opens each report; numbers never mix; guard test.'),
('S04','Staff','Monitoring tasks from the Monitoring PNG become scheduled checks per role (cost %, count variance, wastage review), with helpers from the team.','Idea','4','S02, S03','-','-','-'),
('T01','Transfer','Outlet numbers for every outlet (restaurant and bar) typed in Omar > Transfers > Outlets and printed on the transfer paper (rule 5).','Waiting for you','2','-','Outlet number list from you','3, 4, 5','Paper shows Bus Unit and Ship to from the numbers.'),
('K01','Kitchen','Same pre-batch / prep mechanism for the kitchen: prep containers (e.g. 5 containers x 10 portions) counted at month-end convert back to ingredients by recipe; ingredients leave stock only when a dish is sold. Chef owns recipes.','Idea','4','B05','Chef recipe list','6','-'),
('W01','Wine','Wine pre-batches (sangria etc.): bottle used for a pre-batch stays in stock until the batch is sold; litres counted convert back to bottles (Oyster Bay example).','Planned','3','B05','-','1, 6','Sangria example gives variance 0.'),
('C01','Core','Extend the data model: each person (hired title) belongs to a team (division) and has a "reports to" link; used for hire list, team view and message routing.','Next','1','-','-','40, 43','Registry stores division + reports-to; migration keeps existing managers.'),
('I01','Info','Hospitality reference files from you are stored in this notes file (Waiting for you) and mapped to the position / KPI sheets; limits and approval rules become role settings.','Waiting for you','3','-','The files','-','-'),
]
sheet('Backlog','Backlog','One row per piece of work. Priority 1 = first. Acceptance = how I prove it works.',
 ['ID','Area','What','Status','Priority','Depends on','Needs from you','Rules touched / affected','Acceptance check'],[6,11,70,15,8,20,32,24,44],B,{4:ST})

# ---------------- Beverage spec
S=[
('Sections of the bar inventory','Like the wine cellar header: Storage (spirits, beer, wine for the bar), Pre-batch (made cocktails), Fruit & vegetables, Dry goods (tea, spices, sugar), Soft drinks, Equipment & glassware. Each section has its own places (fridges, shelves). The Sommelier side shows Wine, Glasses, Equipment one under the other.','Bar Manager and Head Bartender see Bar; Sommelier sees Wine.'),
('Placement','Putting an item in a place shows where it sits and how many; it never changes stock. More than the unplaced stock is refused with a "Problem:" message. Same + / − and up/down arrows as the cellar.','Rules 6, 24, 33, 45 apply unchanged.'),
('Stock enters only by the five ways','Sold, add to stock (delivery, manual or photo), transfer, month-end count, wastage. Typing a prepared pre-batch is NOT a stock change; it is a record (see below).','Rule 6.'),
('Units','Litres is the default unit for liquids (0.2, 0.8, 8.2). ml, cl accepted and converted. kg / g for fruit, vegetables and dry goods; pieces for equipment. Each bottle product has its bottle size.','Never hard-code 0.75; read the product size.'),
('Typing amounts','Name and amount in any order, with or without spaces, dash or dot: "Negroni 3 l", "Negroni3l", "3 litre negroni", "Negroni - 3", "Negroni. 3". The app locks on the NAME first (fuzzy, typo tolerant), then the number and unit. Always a card first; wrong name = pick from choices.','Same idea as wastage typing (rule 35).'),
('Recipe book','Each cocktail: name, ingredients with ml, serve size = sum, optional Micros code, optional dilution. Ready recipes plus "+ New cocktail". Edited in Private area: add, correct, remove. Edits are logged.','Signature list comes from you.'),
('Pre-batch card','Typing "free batch" or "pre-batch": the assistant asks "What did you prepare today?" and opens a list. Each row has a search that shows only cocktails and a litre box; empty rows can be added with "+". Save needs every row to be a known cocktail with an amount. Saved as a batch record: date, maker (Head Bartender), cocktail, litres, serves, expiry (shelf life days).','Never touches stock by itself.'),
('Book stock of an ingredient','Opening + purchases + transfers in − transfers out − sales by recipe − wastage. Making a batch does NOT reduce it.','Ingredients in a batch are still in the building.'),
('Selling a serve','Selling 1 Negroni takes 30 ml of gin, 30 ml of Campari, 30 ml of vermouth out of the book stock and takes 90 ml out of the Negroni batch litres.','Sales come from the Micros bar card (B08).'),
('Counting a batch','You count loose bottles and, for batches, litres. The app converts litres to ingredient equivalents by recipe: serves = litres x 1000 / serve ml; each ingredient = serves x its ml. Counted total = loose + batch equivalent. Compare with book stock.','See Worked example sheet.'),
('Batch size check','1 L of a 90 ml cocktail = about 11 serves. One 75 cl bottle each of gin, Campari and vermouth = 25 serves = 2.25 L.','Dilution not included yet (Open question).'),
('Same for wine pre-batches','A bottle used for a sangria stays in book stock until the sangria is sold. Count 4 loose bottles + 1 L sangria (1 bottle per litre) = 5 = book.','Oyster Bay example.'),
('Same for the kitchen','Prep containers (5 x 10 portions) are counted at month-end and converted to ingredients by recipe; ingredients leave stock only when a dish is sold. Cabbage 5 kg comes in and is not removed until dishes are sold.','Kitchen recipes needed.'),
('Typed prepared batch quick path','"Negroni 3 l" typed alone in the Head Bartender chat while the batch card is open adds a row; anywhere else it asks "Is this a pre-batch?" first.','Avoids accidental batches.'),
]
sheet('Beverage spec','Beverage inventory and pre-batch: agreed logic','Write once here, build exactly like this, then it becomes numbered rules in CLAUDE.md.',['Topic','Agreed logic','Note / link to rules'],[34,110,44],S)

# ---------------- Month-end
M=[
('1','Unit counts','Head Sommelier counts wine, glasses, equipment. Head Bartender counts bar: spirits, beer, soft drinks, fruit and vegetables (kg / g), dry goods, pre-batches (litres), glasses and equipment. Kitchen counts by its own owner (to be decided).','Own counting list (rule 23, 32).','Open'),
('2','Unit finishes','Taps "I finished the count".','Count is saved in that unit\'s own database as the month\'s count. File is LOCKED for the counter: no edit, no delete, ever.','Locked'),
('3','Auto copy','At that moment the PDF is made and sent to the Bar Manager\'s counting inbox ("Inventory counting" in his profile).','Bar Manager holds all counts and all recounts.','Locked'),
('4','Message to you','The Bar Manager assistant writes on your phone: "Month-end count finished. Shall I make the recount list?" with the PDF attached.','Message in his chat; phone push depends on the decision in Open questions.','-'),
('5','Combine','Bar Manager adds wastage, transfers, spoilage, consumption (sales by recipe) to each count: one record of every file for the month.','Read only sources.','Locked'),
('6','Recount list','Every difference between counted and expected, even 1 ml or 1 unit, becomes a recount line. Tolerance default 0.','List PDF + in-app card.','-'),
('7','Send recount','The list goes automatically to the Head Sommelier or Head Bartender whose area has differences; Bar Manager is the only one who can open a recount.','Recount results are a new locked file each time.','Locked'),
('8','Close','Each line ends with Matched, or Reason written (unrecorded sale, breakage, comp, transfer, wrong entry).','No line left open at month close.','-'),
('9','Month report','Stock on hand, end-of-inventory cost, missing items with value, wastage, transfers. PDF to you and to the F&B Director.','Costs from the match sheet (rule 15), shown as share of price where relevant (rule 27).','-'),
]
sheet('Month-end and recount','Month-end counting and recount flow','What happens, step by step, after a count. Stock numbers only change through rule 6 (month-end count import).',['Step','Who / what','What happens','Result','Locked?'],[6,18,90,50,10],M)

# ---------------- Staff and access
A=[
('Head Sommelier','Wine stock, wine counts, glasses and equipment counts, wine wastage','Own data only','Own counts until finished; then locked','Recount lists for wine'),
('Head Bartender (new)','Bar stock, pre-batches, bar counts, bar wastage, recipes (edit)','Own data only','Own counts until finished; recipes','Recount lists for bar'),
('Bar Manager','All beverage counts, recounts, monthly record, cost, sales','Team view: Head Sommelier + Head Bartender, side by side, read only','Recount lists, month report, orders','"Count finished" messages with PDF'),
('Executive Chef (and kitchen heads)','Kitchen stock, prep counts, recipes','Team view of Sous Chefs and CDPs','Recipes, orders','Counts of the kitchen units'),
('F&B Director','Nothing of his own stock','Team view across F&B (read only)','Approvals','Month report'),
('You (owner)','Everything','All managers (existing admin inbox)','Everything','Daily report, month report, "count finished" messages'),
('View-only accounts / links','Nothing','What they were given','Nothing (they can only Ask admin)','-'),
]
sheet('Staff and access','Who sees and changes what','Stock numbers are never summed or copied between people (rule 11). A team view only shows each person\'s own numbers next to each other.',['Role','Owns','Can see (read only)','Can change','Gets automatically'],[28,52,52,40,40],A)

# ---------------- Hire titles from tree
try:
    src=load_workbook('/tmp/xl/Hotel_Restaurant_Management_Tree.xlsx',data_only=True)
    jd=[r[2] for r in src['Job Descriptions'].iter_rows(min_row=5,values_only=True) if r[2]]
    rows=[]; n=0
    for r in src['Org Tree'].iter_rows(min_row=5,values_only=True):
        if r[1] is None: continue
        n+=1; has='Yes' if any(j.lower().split(' (')[0].split(' / ')[0] in r[1].lower() or r[1].lower() in j.lower() for j in jd) else 'No'
        rows.append((n,r[3],r[1],r[2],r[4] or '',has))
except Exception as e:
    rows=[(0,'(tree file missing)',str(e),'','','')]
sheet('Hire titles','Positions of the tree as hire titles','Every row becomes a hire title grouped by division. "Job description" = already written in the Job Descriptions sheet of the tree Excel; the rest still need one.',
 ['#','Division','Position','Reports to','Duty Buddy assistant today','Job description written'],[6,22,52,44,24,16],rows,{6:{'Yes':'CFEBDC','No':'F6D5D5'}})

# ---------------- Worked example
we=wb.create_sheet('Worked example')
we['A1']='Worked example: Negroni pre-batch and sangria'; we['A1'].font=Font(name=F,size=15,bold=True,color=DARK)
we['A2']='Blue cells are inputs you can change. Everything else is a formula.'; we['A2'].font=Font(name=F,size=10,color='5F6B68')
def put(cell,v,inp=False,fmt=None,bold=False):
    c=we[cell]; c.value=v; c.font=Font(name=F,size=10,bold=bold,color=('0000FF' if inp else '000000')); c.border=BD
    if fmt: c.number_format=fmt
    return c
for col,w in zip('ABCDEF',[46,16,16,16,16,40]): we.column_dimensions[col].width=w
we['A4']='Recipe (ml per serve)'; we['A4'].font=Font(name=F,bold=True,color=DARK)
for i,h in enumerate(['Ingredient','ml per serve','Bottle ml','Cost per bottle (AED)','Book stock (bottles)','Note'],1):
    c=we.cell(row=5,column=i,value=h); c.font=Font(name=F,bold=True,color='FFFFFF'); c.fill=fill(DARK); c.border=BD; c.alignment=Alignment(wrap_text=True)
ing=[('Gin',30,700,95,6),('Campari',30,700,80,5),('Vermouth Rosso',30,1000,60,5)]
for k,(n,ml,b,cst,bk) in enumerate(ing,6):
    put(f'A{k}',n); put(f'B{k}',ml,True,'0'); put(f'C{k}',b,True,'0'); put(f'D{k}',cst,True,'0.00'); put(f'E{k}',bk,True,'0.0')
put('A9','Serve volume (ml)',bold=True); put('B9','=SUM(B6:B8)',fmt='0')
put('A10','Serves in 1 litre'); put('B10','=1000/B9',fmt='0.0'); put('F10','About 11, as in your example')
put('A12','Batch made today: serves from one bottle of the smallest ingredient',bold=True)
put('A13','Bottle ml used per ingredient in the batch (inputs)'); put('B13',750,True,'0')
put('A14','Serves in the batch'); put('B14','=B13/B6',fmt='0.0'); put('F14','750 / 30 = 25 serves')
put('A15','Batch litres'); put('B15','=B14*B9/1000',fmt='0.00')
put('A17','Month-end count',bold=True)
put('A18','Batch counted (litres)'); put('B18',8.2,True,'0.0')
put('A19','Serves counted in batch'); put('B19','=B18*1000/B9',fmt='0.0')
for i,h in enumerate(['Ingredient','Loose bottles counted','Equivalent inside batch (bottles)','Counted total (bottles)','Book stock (bottles)','Variance (bottles) and value'],1):
    c=we.cell(row=21,column=i,value=h); c.font=Font(name=F,bold=True,color='FFFFFF'); c.fill=fill(DARK); c.border=BD; c.alignment=Alignment(wrap_text=True)
loose=[2.1,1.1,2.27]
for k,r in enumerate(range(22,25)):
    ir=6+k
    put(f'A{r}',f'=A{ir}'); put(f'B{r}',loose[k],True,'0.0')
    put(f'C{r}',f'=$B$19*B{ir}/C{ir}',fmt='0.00'); put(f'D{r}',f'=B{r}+C{r}',fmt='0.00'); put(f'E{r}',f'=E{ir}',fmt='0.00')
    put(f'F{r}',f'=ROUND(D{r}-E{r},2)',fmt='+0.00;-0.00;0.00')
put('A25','Value of variance (AED)',bold=True)
put('B25','=SUMPRODUCT(F22:F24,D6:D8)',fmt='+0.00;-0.00;0.00',bold=True)
put('F25','Negative = missing. Zero tolerance: any non-zero line goes to recount.')
we['A27']='Sangria with Oyster Bay Sauvignon Blanc (wine bottle stays in stock until sold)'; we['A27'].font=Font(name=F,bold=True,color=DARK)
put('A28','Book stock (bottles)'); put('B28',5,True,'0.0')
put('A29','Bottles used per litre of sangria'); put('B29',1,True,'0.00')
put('A30','Sangria counted (litres)'); put('B30',1,True,'0.0')
put('A31','Loose bottles counted'); put('B31',4,True,'0.0')
put('A32','Counted total (bottles)'); put('B32','=B31+B30*B29',fmt='0.0')
put('A33','Variance (bottles)',bold=True); put('B33','=B32-B28',fmt='+0.0;-0.0;0.0',bold=True)
put('F33','0 means the count matches the book')
we.sheet_view.showGridLines=False

# ---------------- Waiting for you
W=[
('Outlet numbers','The number of every outlet (restaurant and bar) for the transfer paper: Bus Unit, Ship to.','Transfers (T01)','Waiting'),
('Hospitality files','Reference files you will send about positions, limits, approval rules. They will be added here and mapped to roles.','I01, S02','Waiting'),
('Signature cocktail list','Names and recipes (ml) of your classic and signature cocktails (about 12 signatures).','B03','Waiting'),
('Cocktail Micros codes and names','Needed so a cocktail sale takes the ingredients out by recipe.','B08','Waiting'),
('Who counts in the kitchen','Which role counts kitchen stock and holds the kitchen recount.','M01, K01','Waiting'),
('Evening files (earlier request)','Ling Ling approval limits and any other documents you planned to send.','S02, I01','Waiting'),
]
sheet('Waiting for you','Waiting for you','Things I cannot invent. Send them any time; I will mark the row Done.',['Item','What exactly','Unlocks','Status'],[34,90,20,12],W,{4:{'Waiting':'F6D5D5'}})

# ---------------- Open questions
Q=[
('Pre-batch dilution','Do batches include dilution water (e.g. 15-20% for stirred drinks)? With dilution 1 L makes fewer serves of pure ingredient. Default now: no dilution.','Changes the litres to ingredient conversion.','Default: none'),
('Bar Manager and edits','Reading of your message: the counter can never change a finished count; only the Bar Manager holds counts and opens recounts. Does the Bar Manager also get to correct a count line himself, or only order a recount?','Defines edit rights.','Default: recount only'),
('Rule 11 and team view','Rule 11 forbids mixing stock between managers. A team view shows each person\'s numbers side by side, read only. Is that what you want? If yes, rule 11 gets a one-line amendment.','Needed for S03.','Default: side by side, never summed'),
('Phone message','A web app cannot push to a closed phone without cloud notifications. Now: message in the Bar Manager chat plus badge when the app is open. Real push needs the cloud account and a notification service.','M02','Default: in-app message'),
('Tolerance','You said even 1 ml is a recount line. Keep zero tolerance for all items including dry goods and produce by weight?','M04','Default: zero'),
('Spoilage vs wastage','Is spoilage the same as the Spoiled reason in wastage (rule 35)?','M03','Default: same'),
('Units shown','Litres everywhere for liquids. Bottles shown beside litres for spirits?','B02','Default: litres with bottles in brackets'),
]
sheet('Open questions','Open questions','Small decisions. If I do not hear otherwise, the default is what I build.',['Topic','Question','Affects','Default if no answer'],[26,100,34,34],Q)

# ---------------- Done log
D=[
('2026-12-20','Sidekick 186: up/down arrows next to every wine on shelf pages and Counting lists','Pushed, 43 guard tests green'),
('2026-12-20','Hotel_Restaurant_Management_Tree.xlsx deepened: 38 job descriptions, 21 reports, confidence levels, 78 sources','Sent'),
('2026-12-20','English PNG set: system diagram, managers, org tree (4), responsibility, monitoring (2)','Sent'),
('2026-12-19','Sidekick 181-185: restaurant delete / archive, hire managers, own AI keys per restaurant, three key kinds','Pushed'),
(UPDATED,'This notes file created','Backlog B01-B08, M01-M05, S01-S04, T01, K01, W01, C01, I01'),
]
sheet('Done log','Done log','Newest on top. I add a line every time something is finished.',['Date','What','Result'],[14,100,50],D)
wb.save('/home/claude/duty-buddy/notes/Duty_Buddy_Notes.xlsx'); print('saved')
