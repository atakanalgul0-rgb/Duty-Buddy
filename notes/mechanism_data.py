# one source for the Excel and the wall chart
# key, operation, title, boss key, deputy who may approve, cover1, cover2, messages to GM
FREE='Free'; REQ='Requests and replies only'
P=[
('own','Top','Owner','', '', '','',FREE),
('gm','Top','General Manager (GM)','own','agm','agm','',FREE),
('agm','Floor','Assistant General Manager (AGM)','gm','','rm','',FREE),
('rm','Floor','Restaurant Manager','agm','arm','arm','',FREE),
('arm','Floor','Assistant Restaurant Manager','rm','','cap','',REQ),
('cap','Floor','Captain / Supervisor','arm','','hw','',REQ),
('hw','Floor','Head Waiter','cap','','wa','',REQ),
('wa','Floor','Waiter / Waitress','hw','','hw','',REQ),
('run','Floor','Food Runner','wa','','att','wa',REQ),
('att','Floor','Attendant (Busser)','run','','run','wa',REQ),
('rec','Reception','Reception Manager','rm','','res','host',REQ),
('res','Reception','Reservations Agent','rec','','host','',REQ),
('host','Reception','Host / Hostess','res','','res','',REQ),
('gr','Guest relations','Guest Relations Manager','rm','','rec','',REQ),
('hc','Kitchen','Head Chef','gm','sc','sc','',FREE),
('sc','Kitchen','Sous Chef','hc','','cdp','',REQ),
('cdp','Kitchen','Chef de Partie','sc','','dcdp','',REQ),
('dcdp','Kitchen','Demi Chef de Partie','cdp','','com','cdp',REQ),
('com','Kitchen','Commis Chef','dcdp','','dcdp','cdp',REQ),
('pas','Kitchen','Pastry Chef','hc','','pcom','',REQ),
('pcom','Kitchen','Pastry Commis','pas','','pas','',REQ),
('cst','Kitchen','Chief Steward','hc','','stw','',REQ),
('stw','Kitchen','Steward / Kitchen Porter','cst','','cst','',REQ),
('hs','Wine','Head Sommelier','gm','ahs','ahs','ss',FREE),
('ahs','Wine','Assistant Head Sommelier','hs','','ss','so',REQ),
('ss','Wine','Senior Sommelier','ahs','','so','',REQ),
('so','Wine','Sommelier','ss','','ss','js',REQ),
('js','Wine','Junior (Commis) Sommelier','so','','so','ss',REQ),
('bm','Bar','Bar Manager','gm','abm','abm','hb',FREE),
('abm','Bar','Assistant Bar Manager','bm','','hb','',REQ),
('hb','Bar','Head Bartender','abm','','bt','',REQ),
('bt','Bar','Bartender','hb','','hb','',REQ),
('bb','Bar','Barback / Bar Attendant','bt','','bt','hb',REQ),
('ev','Events','Events Manager','gm','','evc','',FREE),
('evc','Events','Events Coordinator','ev','','ev','',REQ),
('fin','Finance','Finance Manager','gm','','acc','cc',FREE),
('cc','Finance','Cost Controller','fin','','acc','',REQ),
('acc','Finance','Accountant / Payroll','fin','','fin','',REQ),
('cas','Finance','Cashier','fin','','acc','',REQ),
('pur','Purchasing','Purchasing Manager','gm','','sto','',FREE),
('sto','Purchasing','Storekeeper / Receiver','pur','','pur','',REQ),
('hr','Staff (HR)','HR Manager','gm','','hra','',FREE),
('hra','Staff (HR)','HR Assistant','hr','','hr','',REQ),
]
Y='Your words'; S='My suggestion'
# id, topic, steps, what the approver can do, after the last approval, how fast, source
T=[
('A01','Wine sold and received report',['hs'],'Open the report first, then approve or correct a line','Stock is updated by the normal stock card','Same day',Y),
('A02','Wine order list',['hs','gm','fin'],'Head Sommelier adds, removes, changes quantity. GM can change lines and leave a note','Purchasing places the order; the list shows "waiting for delivery"','Fast',Y),
('A03','Bar sold and received report',['bm'],'Open the report first, then approve or correct a line','Stock is updated by the normal stock card','Same day',Y),
('A04','Bar order list',['bm','gm','fin'],'Bar Manager adds, removes, changes quantity. GM can change lines and leave a note','Purchasing places the order','Fast',Y),
('A05','Kitchen received and used report',['hc'],'Open the report first, then approve or correct a line','Kitchen stock is updated','Same day',Y),
('A06','Kitchen order list',['hc','gm','fin'],'Head Chef adds, removes, changes quantity. GM can change lines and leave a note','Purchasing places the order','Fast',Y),
('A07','Floor supplies order (napkins, sugar, ketchup ...)',['cap','rm','gm','fin'],'Each step can change lines and leave a note','Purchasing places the order','Fast',S),
('A08','Checklist change (add, remove or rewrite a task)',['rm'],'See old and new text side by side; approve, change or reject','The new checklist is used from the next shift','1-2 days',Y),
('A09','Daily checklist finished',['cap'],'See open tasks and who had them','Checklist is closed for that shift','Same shift',S),
('A10','Shift plan, floor',['rm'],'Look and change, or approve at once','Plan is published to the team','Before the week starts',Y),
('A11','Shift plan, wine',['hs','gm'],'Look and change, or approve at once','Plan is published to the team','Before the week starts',S),
('A12','Shift plan, bar',['bm','gm'],'Look and change, or approve at once','Plan is published to the team','Before the week starts',S),
('A13','Shift plan, kitchen',['hc','gm'],'Look and change, or approve at once','Plan is published to the team','Before the week starts',S),
('A14','Shift change or swap, floor',['rm'],'Approve or reject','Plan and checklist names change by themselves','Same day',Y),
('A15','Coming late or leaving early, agreed in a message',['rm'],'One tap inside the chat','The new time is kept with the shift, so the clock-in is not a mistake','At once',Y),
('A16','Clock-in / clock-out correction, with a reason',['gm','fin'],'Open the name, read the reason, approve or reject','Hours go to payroll','Daily list, next morning',Y),
('A17','Hours of the month for pay',['gm','fin'],'See hours per person and every correction','Finance prepares the payments','Monthly',Y),
('A18','Leave request, floor',['rm','hr'],'See who is already off that day','Person is off in the shift plan and hidden in checklists','2-3 days',S),
('A19','Month-end count, wine',['hs','fin'],'See counted against stock, ask for a recount','Count becomes the stock and is locked','Month end',S),
('A20','Month-end count, bar',['bm','fin'],'See counted against stock, ask for a recount','Count becomes the stock and is locked','Month end',S),
('A21','Month-end count, kitchen',['hc','fin'],'See counted against stock, ask for a recount','Count becomes the stock and is locked','Month end',S),
('A22','Count of floor equipment (glasses, cutlery, linen)',['cap','rm'],'See counted against last count','Count is saved','Monthly',S),
('A23','Wastage and breakage, wine',['hs'],'See item, amount and reason','Recorded; stock follows the wastage rule','Same day',S),
('A24','Wastage and breakage, bar',['bm'],'See item, amount and reason','Recorded; stock follows the wastage rule','Same day',S),
('A25','Wastage, kitchen',['hc'],'See item, amount and reason','Recorded','Same day',S),
('A26','Discount or free item for a guest',['rm'],'Approve, lower or reject','Shown on the daily report','At once',S),
('A27','Wine list or wine price change',['gm','fin'],'See old and new price and cost %','List is updated','2-3 days',S),
('A28','Food menu or price change',['gm','fin'],'See old and new price and cost %','Menu is updated','2-3 days',S),
('A29','Cocktail menu or price change',['gm','fin'],'See old and new price and cost %','Menu is updated','2-3 days',S),
('A30','Event offer to a guest',['gm'],'Change price or menu, approve','Offer can be sent','Fast',S),
('A31','Payment to a supplier',['fin','gm'],'See invoice, order and delivery together','Payment is made outside the app by Finance','Weekly',S),
('A32','New supplier',['fin','gm'],'See prices and papers','Supplier can be chosen in orders','2-3 days',S),
('A33','New person in the team',['gm'],'Check title, duties and who the person reports to','Invitation goes to the company email or phone','2-3 days',S),
('A34','Cash difference at closing',['rm','fin'],'See counted against system, read the reason','Recorded in the daily report','Same night',S),
('A35','Change of personal details',['hr'],'Compare with the document','Staff file is updated','2-3 days',S),
]
# duties: key -> (duty, how often, type Do/Check/Approve, topic)
D={
'own':[('See the monthly result and the big decisions','Monthly','Check',''),('Choose who decides what when the restaurant is set up','At set-up','Approve','')],
'gm':[('Approve orders of wine, bar, kitchen and floor before Finance','Daily','Approve',''),('Approve clock corrections and the hours of the month','Daily','Approve',''),('Approve shift plans of wine, bar and kitchen','Weekly','Approve',''),('Approve menu, price and event offers','When needed','Approve',''),('Hire a person: title, legal name, company email or phone','When needed','Do',''),('Check the daily report: sales, cost, problems','Daily','Check','')],
'agm':[('Stand in for the GM when the GM is off','When needed','Approve',''),('Check that all departments sent their reports','Daily','Check',''),('Follow up open approvals that are late','Daily','Check','')],
'rm':[('Approve shift plan, shift changes and leave of the floor','Weekly','Approve',''),('Approve checklist changes','When needed','Approve',''),('Approve discount or free item for a guest','During service','Approve',''),('Correct a clock-in or clock-out and write the reason','Daily','Do','A16'),('Send the hours of the month','Monthly','Do','A17'),('Prepare and update the checklists','When needed','Do',''),('Hold the briefing, be on the floor, solve complaints','Daily','Do',''),('Look at sales, staff hours and guest comments','Daily','Check','')],
'arm':[('Run the floor when the Restaurant Manager is off','When needed','Do',''),('Table and station plan before service','Daily','Do',''),('Check opening and closing of the restaurant','Daily','Check',''),('Suggest a new person for the floor','When needed','Do','A33')],
'cap':[('Give every checklist task to a person who is on shift at that hour','Every shift','Do',''),('Make the weekly shift plan of the floor','Weekly','Do','A10'),('Suggest a checklist change','When needed','Do','A08'),('Close the daily checklist: all done or reason written','Every shift','Approve',''),('Lead a section, coach waiters, tell 86 and specials','Every shift','Do',''),('Ask for a discount or free item for a guest','During service','Do','A26')],
'hw':[('Write the missing supplies: napkins, toothpicks, sugar, ketchup, mayonnaise','Daily','Do','A07'),('Run the opening and closing checklist with the team','Every shift','Do','A09'),('Count glasses, cutlery and linen','Monthly','Do','A22'),('Lead the station and help new waiters','Every shift','Do','')],
'wa':[('Set the section, take orders, serve, reset tables','Every shift','Do',''),('Tell the kitchen about allergies','Every order','Do',''),('Do the checklist tasks with own name on them','Every shift','Do',''),('Ask for a shift change or swap','When needed','Do','A14'),('Say when coming late or leaving early','When needed','Do','A15'),('Ask for leave','When needed','Do','A18')],
'run':[('Bring food from the pass to the right table and seat','Every shift','Do',''),('Check plate, table number and allergy note at the pass','Every shift','Do','')],
'att':[('Clear and clean tables, refill water, bread, cutlery','Every shift','Do',''),('Clean tables and chairs at night, as in the closing checklist','Every night','Do','')],
'rec':[('Manage bookings, capacity and waiting list','Daily','Do',''),('Check no-shows and VIP notes','Daily','Check',''),('Plan the reception team','Weekly','Do','A10')],
'res':[('Answer and confirm bookings, write VIP, allergy, birthday','Daily','Do',''),('Send reminders before the booking','Daily','Do','')],
'host':[('Greet and seat guests, keep the table plan right','Every shift','Do',''),('Tell the floor about waiting time','Every shift','Do','')],
'gr':[('Look after VIP and regular guests','Daily','Do',''),('Write complaints and what was done','Daily','Do',''),('Ask for a free item for a guest','When needed','Do','A26')],
'hc':[('Approve kitchen orders: add, remove, change quantity','Daily','Approve',''),('Approve kitchen reports, wastage and count','Daily','Approve',''),('Change the food menu or a price','When needed','Do','A28'),('Decide 86, push and do-not-push dishes','Daily','Do',''),('Check food safety and food cost','Daily','Check','')],
'sc':[('Make the kitchen order list','Daily','Do','A06'),('Make the kitchen shift plan','Weekly','Do','A13'),('Run the pass and the shift','Every shift','Do',''),('Write received and used products','Daily','Do','A05')],
'cdp':[('Run one station, keep recipe and quality','Every shift','Do',''),('Write wastage of the station','Daily','Do','A25'),('Count the station','Monthly','Do','A21')],
'dcdp':[('Prepare and cook for the station','Every shift','Do',''),('Tell the station chef what is missing','Daily','Do','')],
'com':[('Preparation, cleaning and labels with date','Every shift','Do',''),('Write fridge temperatures','Daily','Do','')],
'pas':[('Plan and make desserts and bread','Daily','Do',''),('Make the pastry order list','Daily','Do','A06')],
'pcom':[('Prepare and plate desserts','Every shift','Do','')],
'cst':[('Plan dishwashing and deep cleaning','Weekly','Do',''),('Ask for cleaning products','Weekly','Do','A06')],
'stw':[('Wash dishes, clean kitchen, take out waste','Every shift','Do','')],
'hs':[('Approve wine orders: add, remove, change quantity','Daily','Approve',''),('Approve sold, received and wastage reports','Daily','Approve',''),('Change the wine list or a wine price','When needed','Do','A27'),('Finish the month-end count and explain differences','Monthly','Check',''),('Check wine cost and best sellers','Weekly','Check',''),('Train the team about wine','Weekly','Do','')],
'ahs':[('Make the wine shift plan','Weekly','Do','A11'),('Check the cellar and open bottles','Daily','Check',''),('Stand in for the Head Sommelier','When needed','Approve','')],
'ss':[('Make the order list of missing wines','Weekly','Do','A02'),('Lead wine service on the floor','Every shift','Do','')],
'so':[('Write wines sold and received','Daily','Do','A01'),('Recommend and serve wine','Every shift','Do',''),('Write corked, broken or spoiled bottles','Daily','Do','A23'),('Count the wine','Monthly','Do','A19')],
'js':[('Fill the fridges and shelves, polish glasses','Every shift','Do',''),('Help with delivery and count','When needed','Do','')],
'bm':[('Approve bar orders: add, remove, change quantity','Daily','Approve',''),('Approve bar reports, wastage and count','Daily','Approve',''),('Change the cocktail menu or a price','When needed','Do','A29'),('Check bar cost and pouring','Weekly','Check','')],
'abm':[('Make the bar order list','Weekly','Do','A04'),('Make the bar shift plan','Weekly','Do','A12'),('Check opening and closing of the bar','Daily','Check','')],
'hb':[('Write bar products sold and received','Daily','Do','A03'),('Prepare batches and recipes','Daily','Do',''),('Count the bar','Monthly','Do','A20')],
'bt':[('Make drinks by the recipe, measure pours','Every shift','Do',''),('Write broken or wasted bottles','Daily','Do','A24')],
'bb':[('Refill ice, fruit, glasses and fridges','Every shift','Do','')],
'ev':[('Prepare the event offer with menu and price','When needed','Do','A30'),('Tell kitchen, bar and floor about the event','When needed','Do','')],
'evc':[('Prepare the event sheet and table plan','When needed','Do','')],
'fin':[('Give the last approval for orders, with cost and total','Daily','Approve',''),('Approve supplier payments and new suppliers','Weekly','Approve',''),('Prepare salaries after the hours are approved','Monthly','Do',''),('Check cost and budget','Weekly','Check','')],
'cc':[('Compare order, delivery and invoice','Daily','Check',''),('Check month-end counts and differences','Monthly','Check','')],
'acc':[('Prepare payments to suppliers','Weekly','Do','A31'),('Keep the pay file of every person','Monthly','Do','')],
'cas':[('Close the cash and write any difference','Every night','Do','A34')],
'pur':[('Place approved orders with the supplier','Daily','Do',''),('Find and compare suppliers','When needed','Do','A32'),('Follow late deliveries','Daily','Check','')],
'sto':[('Receive goods, compare with the order','Daily','Do',''),('Give goods out and write transfers','Daily','Do','')],
'hr':[('Keep staff files: name, contact, documents and numbers of the country','Daily','Do',''),('Approve changes of personal details','When needed','Approve',''),('Approve leave after the department','When needed','Approve','')],
'hra':[('Update a personal detail from a document','When needed','Do','A35'),('Follow end dates of documents','Weekly','Check','')],
}
# chart columns: (chain keys, first level)   level 0 owner, 1 gm
COLS=[(['agm','rm','arm','cap','hw','wa','run','att'],2),(['rec','res','host'],4),(['gr'],4),
(['hc','sc','cdp','dcdp','com'],2),(['pas','pcom'],3),(['cst','stw'],3),(['hs','ahs','ss','so','js'],2),(['bm','abm','hb','bt','bb'],2),(['ev','evc'],2),(['fin','cc','acc','cas'],2),(['pur','sto'],2),(['hr','hra'],2)]
COLOR={'Top':'0E4F4B','Floor':'1F6F8B','Reception':'6B5CA5','Guest relations':'8E5B9C','Kitchen':'B5532A','Wine':'8A1C3B','Bar':'A8741A','Events':'4D7C3A','Finance':'2F5597','Purchasing':'52667A','Staff (HR)':'A14A76'}
K={p[0]:p for p in P}
assert set(D)==set(K) and all(s in K for t in T for s in t[2]); TI={t[0]:t for t in T}
used={d[3] for v in D.values() for d in v if d[3]}; assert used==set(TI),set(TI)-used
assert sorted(k for c,_ in COLS for k in c)==sorted(k for k in K if k not in('own','gm'))
C3={'hs':['ahs','ss','so'],'bm':['abm','hb','bt'],'hc':['sc','cdp'],'cap':['hw','wa'],'ahs':['ss','so'],'ss':['so','js'],'abm':['hb','bt'],'arm':['cap','hw'],'hb':['bt'],'so':['ss','js'],'cst':['stw'],'rm':['arm','cap']}
def covers(k): return (C3.get(k) or [x for x in K[k][5:7] if x])[:3]
def deps(k): return ['agm','rm','arm'] if k=='gm' else [x for x in [K[k][4]] if x]
C3['gm']=['agm','rm','arm']
def resolve(hired):
    h=set(hired)|{'own'}; up={}; ap={}; do={}
    for p in P:
        k,b=p[0],p[3]; up[k]=(b if b in h else (ap[b] if ap[b]!=k else up[b])) if b else ''
        ap[k]=k if k in h else next((x for x in deps(k) if x in h),up[k])
        do[k]=k if k in h else next((c for c in covers(k) if c in h),up[k])
    def route(t,start):
        d=do[start]; out=[]
        for s in TI[t][2]:
            a=ap[s] if ap[s]!=d else (up[s] if up[s]!=d else '')
            if a and (not out or a not in out): out.append(a)
        return out
    return up,ap,do,route
START={}
for k in D:
    for d in D[k]:
        if d[3] and d[3] not in START: START[d[3]]=k
START.update(A10='cap',A26='cap',A33='arm',A06='sc')
