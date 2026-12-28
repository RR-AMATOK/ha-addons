# Changelog

## 0.10.15

**Fix: household plans on a shared browser, three tax figures, the total at filing, and edits to transactions**

- After updating, reload every open Finance page once.
- On a browser your household shares, one person's figures could be shown or saved as another's. The page now waits until Home Assistant says who is signed in before it shows a plan, accepts typing or saves anything. Before, when that check failed, it assumed you were the owner.
- When someone else signs in on the same browser, the page switches to their plan and reloads. If the previous person's last change may not have been saved, the page says so and tries to keep a copy in the device's downloads (a file whose name starts with "fps").
- A What-If is offered only to the person who made it. Closing the app right after activating one no longer loses the figures.
- From 1 January the app moves to the 2027 tax tables by itself. Before, just opening Budget after that could save your plan again, as if you had changed it. That update no longer counts as a change of yours.
- "Marginal — next $": when none of your income is taxable, the federal part is now 0%, not 10%. Example, single, 2026, Texas, wages $10,000: 17.65% before, 7.65% now. The Traditional vs Roth advice uses the same rate, so at gross income up to $16,100 it can now say Roth.
- An HSA amount larger than your pay can hold is no longer lost: it now lowers your income tax, up to the yearly limit. Example, single, 2026, no wages, HSA $4,400, long-term gain $80,000: tax on the gain $2,167.50 before, $1,507.50 now.
- That part lowers no Social Security or Medicare tax, so payroll tax can now show higher. Example: wages $24,000, 401(k) $22,000, HSA $4,400: $1,499.40 before, $1,683 now.
- Long-term gains and qualified dividends are never taxed above your ordinary rates. Example, single, 2026, wages $65,550 and a $950 gain: $142.50 before, $114 now. This fixes the known limit listed under 0.10.14.
- "Owed at filing": if the 22% taken from your bonus is more than the tax due on it, the extra now counts. Example, single, 2026, no wages, a $20,000 bonus and a $60,000 long-term gain: $2,168 owed before, $1,842 back now. This counts only your bonus and investments, not your whole tax return.
- The total there is now the two amounts shown, added, so it can differ by $1 from before ($150 and $200 make $350, not $351). When nothing is due at filing but estimated payments are still asked for, the total says "see estimates below".
- Editing a transaction now follows the same rules as adding one: an edit can no longer turn a split into money in or into a transfer, or leave your partner's share on money in. The app's own screens did not offer these edits. This matters if you use the API, which also refuses new money in with a partner's share.
- Card payments: an amount below your partner's share on the paying side is now refused ("Could not update payment"), for example lowering $100 to $50 with a $60 share. Saving without changing the amount no longer rewrites the paying side.
- After leaving a What-If, the Investment income and Catch-up headings now match their fields, instead of still showing the What-If's amounts.
- On phones, the Monthly and Per paycheck salary boxes now show the whole amount.
- Known limit: on a shared browser, a tab opened just after a different person signs in can still show, and save, the other person's figures. Check whose plan is open before you type, and reload the page if it is not yours.
- Known limit: on a device you have not used for a while, wait a few seconds after opening the app before you type. What you type before the newest plan arrives can replace it.
- Known limit: a budget amount typed while the page is still starting may not reach your other devices until your next edit.

## 0.10.14

**Fix: tax on shares sold at a loss, and deletes that could take unrelated transactions with them**

- When you sell ESPP or RSU shares at a loss, the loss now first reduces your gains. After that, at most $3,000 a year lowers your other income. This fixes the known limit about sales at a loss listed under 0.10.13.
- Example, single, 2026, wages $80,000 and a long-term loss of $10,000 on RSU shares: $0 before, a saving of $660 now, with $7,000 carried forward.
- If you had a short-term loss, the saving shown can now be smaller than before, because the $3,000 limit was missing. The same example with a short-term loss: a saving of $2,200 before, $660 now.
- The page shows what carries forward to next year. The app does not use that amount in next year's figures.
- The "Owed at filing" card now also opens for a sale that only saves you tax. It says "Back at filing" when the total is money back or less to pay, and it names any Washington tax that is still due.
- ESPP shares sold too early to get the special ESPP tax treatment (the "Qualifying disposition" box is off), for less than they were worth when you bought them: your discount now counts in full as ordinary income, and the fall in price as a loss.
- Losses no longer reduce your qualified dividends.
- Deleting a transaction no longer also deletes unrelated ones that were left with an empty pairing label. Only a direct API call could leave an empty label, and the API now refuses to change the label of an existing transaction. Transactions that share a label, such as the same `transfer_group` in an import, are still deleted together.
- Still not covered: losses carried in from earlier years, and wash sales (buying the same shares again shortly before or after selling them at a loss).
- Known limit: just above the 0% band for long-term gains, the tax on gains can show slightly too high (by up to $57 on a joint return for 2026, and up to $58.50 for 2027).

## 0.10.13

**Fix: 2027 capital-gains limits, the unused part of your standard deduction, and tax on investments in a year with a bonus**

- The 0% and 15% capital-gains limits now follow the tax year, so from 1 January your long-term gains and qualified dividends are no longer taxed with the 2026 limits. In 2027, for single filers, 0% applies up to $51,050 of taxable income and 15% up to $563,200. For married filing jointly it is $102,100 and $633,600. The 2026 limits do not change.
- When your wages are below the standard deduction, the unused part now lowers the tax on your bonus and investment income. Before, it was lost. Example, single, 2026, no wages and a long-term gain of $60,000: the federal tax goes from $1,582.50 to $0.
- Investment income is now taxed on top of your wages plus your bonus, as on one tax return, so a bonus can raise the tax on your gains and interest. Example, single, 2026, wages $480,000, bonus $100,000 and a long-term gain of $50,000: investment tax goes from $9,400 to $11,900.
- The page no longer says your bonus is "taxed separately". It is still not part of total tax or take-home.
- Known limit: when you sell ESPP or RSU shares at a loss, the tax shown can be too low or too high, because the $3,000 yearly loss limit and the way losses offset other gains are not handled correctly yet. In a year with a bonus, a short-term loss can now show even less tax than before. Don't rely on these figures for a sale at a loss until the fix, which is planned next.

## 0.10.12

**Fix: editing an amount keeps its splits and partner share intact, comma-decimal browsers no longer corrupt amounts, and Overview links are easier to see**

- Changing a transaction's amount no longer breaks what is attached to it. A split transaction can no longer have its amount changed (delete it and enter it again instead), a new amount below the partner's share is refused, and changing one side of a card payment or transfer updates both sides together. When a save is refused, the row stays open with what you typed and the reason shows right under it.
- If your browser writes decimals with a comma, saving a ledger row no longer rewrites the amount. Before, $100.00 could come back as $10,000.00, and $2,000.00 as $2.00.
- The links on Overview now meet the contrast standard in all three themes, and they are underlined, so they no longer stand out by colour alone.

## 0.10.11

**Fix: What-If keeps 2027 401(k) and HSA amounts, and saves the employer match**

- What-If scenarios that start in 2027 now keep 401(k) and HSA amounts above the 2026 limits when you resume a scenario, open a saved draft, or let go of "hold: real". Before, they were cut back to the 2026 limit.
- If the 2027 tax limits can't load, you now see a notice, and your amounts are left alone.
- The employer 401(k) match is now saved, in your plan and in What-If scenarios.
- Discard on the resume bar now sticks.

## 0.10.10

**Fix: card sizes on phones (Overview and Washington vs Texas)**

- On phones, the Net Worth Forecast card on Overview now lines up edge to edge with the Annual Take-Home box. It used to sit 12px in from each side.
- On Washington vs Texas, the region dropdowns now match the width of the fields around them. They used to sit narrow, on the 192px column.
- Desktop is unchanged. Everything at 481px and up renders exactly as before.

## 0.10.9

**New: a Reports screen on Actuals, a Household view, a job-change switch, and your investing total with the rent help**

**Reports (Actuals ▸ Reports)**

- A second screen on Actuals that shows where your money went for a month, a year or year to date, and how it compares.
- Pick **vs previous**, **vs last year** or no comparison, and step through periods. The verdict comes first ("April: $4,120, 12% more than March"), with the date range, what is pending, and how current the logging is underneath.
- The table breaks the spending down by bucket, and below it "What moved" lists the biggest category changes — tap one to jump to that row in the table.
- A 12-month chart marks each month as fully logged, partly logged or not logged, with the average of the complete months.
- It is honest about incomplete data: a month that is only partly logged is not compared, and a year in progress against a whole year is not called more or less. One spending definition, as in Plan vs actual and Overview: your share; card payments and transfers excluded, refunds subtract, investing apart.

**Actuals card totals follow the bucket filters**

- The totals line above the ledger used to show each card's whole balance no matter which bucket filter you had on. Now an account filter still shows the card's own Owed and Pending; a bucket filter shows that bucket's share of them (the same split Your cards lists); and a finer filter (category, tag, amount, shared) shows just what the rows prove — Charges, Paid, Pending and their net — with a line saying Owed is a card balance and so needs at most a bucket filter.

**Household: a bill you help with, and a Me / Household view (Budget ▸ Household)**

- A new **Household** card on Budget, for projecting with your partner's numbers without merging your finances.
- **A bill you help with:** set an amount per month and the bill it joins (Rent by default). It appears in the budget as an extra row under that bill — the Actuals plan line is the bill plus the help, your Remaining drops once, and your partner owes her share of that bill less the help, both when you type a transaction and when a scheduled bill is confirmed.
- **What she invests:** her investing per paycheck, pay frequency, invested balance and monthly spending.
- On the **FIRE tab and the Overview forecast** there are now **Me / Household** chips. Household layers her per-paycheck investing, what she has invested today and her yearly spending onto your own figures; Me is exactly as before, and it is what your plan and progress log are measured against. The chips only change what is shown — your inputs are never touched.
- Everything is view-only: nothing is merged and nothing is shared. With no household details filled in, everything looks as before.

**Job change: an on/off switch (Tax ▸ Changing jobs mid-year)**

- A switch at the top of the Job change card: "Use this job change in my budget".
- On: your budget runs on the job change's paycheck figures, and Tax tab edits won't move it. Off: the card grays out, and your budget runs on the Tax tab take-home again (the catch-up take-home, in catch-up mode).
- Switching off keeps everything on the card; the Budget shows a line naming where your monthly base runs from, with a link back to the card.

**Investing total, with the rent help you give (Budget ▸ Budget summary)**

- In By bucket, under Investments: a **Rent help** row — the amount, at your pay frequency — and a bold **Investing total** row that adds it to your own investing, per paycheck, per month and per year.
- The **Investing** tile counts the help too: its figure, its percentage and its grade against the target, and its source line names it ("plan + payroll + $214.00 Rent help").
- The help is still spent once, in the bill it joins, so nothing is double-counted. With no help set, the budget looks exactly as before.

## 0.10.8

**New: the 2027 IRS figures, and What-If scenarios that use them**

- The app now knows the 2027 limits: 401(k) $25,500, IRA and Roth IRA $7,500, HSA $4,500 self-only /
  $9,000 family, the §415(c) total 401(k) cap $75,000, the Roth IRA income range ($158,000-$173,000 single),
  the 2027 tax brackets, the $16,600 standard deduction and the $192,300 Social Security wage base.
- **Your real plan stays on 2026 until 1 January**, then moves to 2027 by itself. Tax-table figures you never
  changed move to the new year; any figure you typed yourself is kept.
- **A What-If uses the year it starts in.** Set "Activate from" (under Details) to January 2027 or later and the
  scenario uses the 2027 figures; the banner says "2027 IRS figures". Leaving the what-if, or holding "real",
  puts your real numbers back on 2026. Activating a 2027 what-if keeps your real tax tables on 2026.
- The Max-out planner quotes the year's caps (it had $72k and $24,500 written in), and in a year that has not
  started yet it does not count this year's contributions as already in.
- On the add-on, the new year begins on the server's date, which is usually UTC: in US time zones that is the
  evening of 31 December.

## 0.10.7

**Fixed: card groups (and other changes) could disappear after an update or when you used a second device**

A device left open on an old copy of your plan, such as the Home Assistant app in the background, could save
that old copy over a newer one. Just opening Budget on it counted as a change. Opening the app again then pulled
the older copy, and the card groups were gone. Now an identical re-save is not treated as an edit, and a device
that comes back to the foreground checks for newer data first. Open the app once on every device after updating.
If your groups are already gone you will need to set them again once.

**New look: "Your cards"**

- Each card that owes money is a rounded panel: the card name, the Owed amount large underneath, then
  "Carried in + Charges - Paid" so you can see where the number comes from without opening anything.
- What is still owed in each bucket (Need, Want...) sits on the right, only for buckets that owe money, and adds
  up to the card's Owed. Cards that are paid off are a plain, compact line.
- Pay is a clear button on every card. A group is one rounded card with a menu (Rename, Edit tag) and an optional
  tag such as "Personal".
- Open a card for the statement (carried in, charges, paid, owed, pending, owed with pending) and its payments.
  One word, "Owed", is used everywhere.
- A card in credit no longer makes a group or the total say "Paid off" while money is still owed.
- Fixed: clicking Record payment twice quickly recorded two payments. An amount of $0 now says why it was refused.

**Ledger totals**

- For a card the line now reads Charges (settled only), Paid, Owed (the card's own balance, the same number the
  card list shows), Pending and Owed with pending. The "All cards" and "Whole month" comparison lines are gone.

**Cash vs cards (from 0.10.6)** keeps its results first, with the rules for each account behind Edit.
## 0.10.6

**New: Actuals "Sinking funds" card becomes three tabs, and "Cash vs cards" tells you whether you can pay every card**

- **Tabs:** Sinking funds, Cash vs cards and Ventures now share one card on Actuals. The tab you used last is remembered.
- **Cash vs cards:** the answer comes first ("Yes, you can pay all 3 cards now" or "Not yet. Short by $X"), then one row per
  card saying **Pay now**, **Pay part** or **Wait** and which account pays it. Each account has a one-line rule
  ("Only Amex Gold - Need + Want") with an **Edit** button; the controls stay collapsed until you open them.
- **Joint and earmarked money:** an account can be limited to chosen cards and chosen buckets (need, want, travel...), so
  money set aside for one use is not counted toward another.
- **Fund pace:** each sinking fund shows whether its monthly contribution reaches the target by the target date - On target,
  Over or Under.

**Fixed: paying a card did not lower the money in the account that paid it**

- The payment form now defaults to a real account (the one you used last) and balances reload as soon as a payment is saved.
- A payment recorded on the same day you typed the balance now moves that balance. A payment recorded before you saved the
  balance is not counted twice; a pending row counts from the moment you confirm it; typing the balance again re-sets the
  starting point. This changes how every account balance is calculated, so check a few against your bank.

## 0.10.5

**Budget: your employer's HSA money now counts toward Investments**

In the Budget tab's "By bucket" summary, the employer HSA contribution (from the Tax tab) gets its own line
under Investments, labelled as paid by your employer. It is included in the Investments total, the investing
percentage and the note under the table. It never comes out of your pocket, so Remaining, Allocated, the
per-paycheck line and the plan Actuals compares against are unchanged.

## 0.10.4

**New: totals for the transactions you are looking at**

Above the ledger on Actuals, a line shows the totals for the rows currently shown. When a filter is on, a
second line gives something to compare against.

- With no card in view: **In**, **Out** (refunds reduce it) and **Net**. Transfers between your own accounts are left
  out, and the line says how many. The comparison line is the whole month.
- Whenever a credit card is in view it switches to **Charges**, **Paid** (payments and refunds) and **Owed
  this month**, and counts ONLY card money: paychecks and checking/savings rows are ignored (the line says
  how many). The comparison line is all your cards.

**Fixed: with a job change applied, your monthly take-home still did not give up the Roth IRA**

When your budget amount comes from a job change (the paycheck figures in the Job change card), it is
a payslip number, and a payslip has no Roth IRA line, so the Roth was never taken out of it. The
budget treated that amount as already net of the Roth and left Remaining alone. It now takes the Roth
off in that case, so changing the Roth IRA moves the green or red Remaining. A base that follows the
plain Tax-tab take-home is still charged only once.

Also: the "Investments · from Tax tab" box now lines up with the other budget boxes (its total sits
in the same column, and its action no longer spills past the edge).

## 0.10.3

**Fixed: changing your Roth IRA did not change what is left in your budget**

If your budget amount is a figure you typed (rather than following your Tax-tab take-home), the
Roth IRA was in neither side of "Allocated … Remaining …", so raising or lowering it on the Tax tab
left the green or red number exactly where it was. A Roth IRA is not taken out by payroll, so it
comes out of the money you budget from. It now counts as allocated and reduces what is left.

If your budget amount follows your take-home, nothing double-counts: take-home was already lower
by the Roth, so what is left moves once, as before.

## 0.10.2

**Fixed: the Actuals tab on a phone**

- **The transaction list now fits.** It was a nine-column table that scrolled sideways: headers broke
  letter by letter, "out" and the date wrapped, the bucket badge stacked one letter per line, and the
  filter buttons were cut off. On a phone each transaction is now two lines, with the date, payee,
  amount and the edit and delete buttons on the first, and the flow, bucket, category, tags, account
  and status on the second. The edit and delete buttons are full-size tap targets, and editing a row
  in place works at phone width. On a computer nothing changes.
- **The Ventures form is one column.** Each field used to sit a little further right than the one
  above it, leaving a wide empty gap on the left.
- **Log it:** the Date and Account fields no longer run into each other, the Tags field is a single
  box, and "Save current" stays with the Quick list instead of sitting alone.

**Fixed: the Roth IRA line was missing from the budget summary.** "Allocated X of Y" left out the
Roth IRA line you can see in your Investments bucket. It now counts on both sides, so what you have
left over does not change, and the summary agrees with the "Spent + invested" table below it.

## 0.10.1

**Fixed: your spending was counted three different ways on three screens**

The Actuals tab, the Overview's "Am I on track this month?" tile and FIRE each worked out "what
did I spend" on their own, and they disagreed. Now there is one definition, and all three read it.
It counts your share of every purchase, refunds subtract, and card payments and investing are not
spending.

What changes on screens you know:

- **Actuals Outflow** now matches the bars above it. Before, the bars took out your partner's share
  and the Outflow total did not, so August read $8,724 against bars that added to $6,971. It now
  reads $6,971. The household total and your partner's share are shown under it, with a note when
  some of it is still pending.
- **Investing** sits below the total as "Invested · not in Outflow".
- **"Am I on track this month?"** was counting every card payment as spending (about $5,000 a
  month) and adding refunds instead of subtracting them. It now counts only what you spent. When
  nothing has been logged recently it says "Logged through Sep 14 · N days ago" and gives no
  verdict, instead of "Trending under, nice cushion" over an empty month.
- **FIRE** averaged your last 12 months even though only 4 have any data, so the trailing figure
  was about a third of the truth. It now counts only months with entries, and says so when it
  falls back to your plan.
- **Bar colours were backwards:** a bucket under budget showed a red "+", over budget a green "−".
  The sign now means what it says: "+" is over budget, shown red.

**Safer: "Sync plan" on a past month asks first.** It replaces that month's saved plan with
today's income and savings target and could not be undone. It now names the plan it will replace
and today's figures, and only goes ahead if you agree. The current month still saves in one tap.

**Fixed: choosing "—" (uncategorized) for a bucket when editing a transaction did nothing,** and
the editor said "Updated" anyway. It now saves, and any save the server refuses says so.

## 0.10.0

**New: tags on scheduled payments and deposits**

A scheduled bill had no tags of its own. When it posted, it borrowed tags from the payee — but only
from a payee you had corrected by hand, and only when the schedule's payee matched it exactly. Most
bills matched nothing, so a phone bill logged from its schedule arrived untagged, while the same
bill typed in by hand carried its tags.

The schedule form now has a **Tags** field, next to Category:

- every payment the schedule posts — automatically, or when you log a varying amount — carries
  exactly those tags
- a schedule with no tags still borrows the payee's tags, as before
- changing the tags affects **future** payments only; ones already in your ledger keep theirs
- **Change this one and all future** carries the tags over to the new series
- tags show on each schedule in the list

Unticking **Recurring bill** on a budget line, or archiving it, used to remove a plain monthly bill
without asking, since ticking the box again rebuilt it. A rebuilt bill would not have its tags, so
a tagged bill now asks first and names the tags that go with it.

**Fixed:** a payee's tags were dropped from a scheduled payment when you already had the same tag
spelled with different capitals ("phone" vs "Phone").

## 0.9.9

**New: archive a budget line instead of deleting it**

A budget line you stop paying had only one exit — **Remove this line** — and it took everything
with it: the amount, the sales-tax setting, your share of a split, and no way back. It also
quietly rewrote your past. Because every month's plan-vs-actual reads your *current* budget,
deleting a line meant last August's spending on it suddenly had no plan to compare against and
dropped into **Unplanned**, as though you had never budgeted for it at all.

The row's ⋮ menu now offers **Archive this line**. An archived line:

- leaves your budget and every total, so what you plan to spend is what you actually plan to spend
- **stays in every month before you archived it** — last August still shows the line, still counts
  your spending against it, and still keeps those transactions out of Unplanned
- sits in an **Archived lines** list at the bottom of the Budget tab, showing which bucket it came
  from, what it was, and when you retired it — with **Restore** to put it back exactly as it was

If the line was set up as a recurring bill, archiving stops the bill, because a line you have
retired should not keep arriving in your ledger. A rule you shaped by hand — twice-monthly, a
weekend shift, an end date — is named before it goes, and saying no there cancels the whole thing
rather than leaving a line out of your budget that is still taking money from your account.
Restoring a line does **not** switch the bill back on; that is yours to decide.

**Remove this line** is still there, now called **Remove permanently**, and still does exactly
what it says.

Shared household lines cannot be archived yet — those are agreed with someone else, so retiring
one is a conversation, not a click.

## 0.9.8

**Fixed: money you had logged was missing from your account balance**

A paycheque logged as *pending* — money that has landed in your records but has not cleared the
bank yet — was left out of the balance on **Setup ▸ Accounts**, and nothing on the row said so.
The balance simply read low. From the outside that is indistinguishable from the app having lost
the transaction.

Pending money genuinely should not be counted as cash you hold, so the balance itself has not
changed. What changed is that the app now **shows you what it is holding back**: the row reads
`$1,722  +$710 pending`, so the number and the reason for it are in the same place. Accounts with
nothing pending look exactly as before.

**Fixed: the date beside a balance described the wrong thing**

A balance read "(as of 09-14)" when it already included everything you had logged since — so the
app was telling you the number was older than it was, on the very screen you would check to find
out. It now reads "(last set 09-14)", which is what that date has always meant: the day you last
confirmed the balance against your bank.

**Fixed: some spending could not be moved out of Unplanned**

If a category was being counted as another name — a spelling alias, like *Miscellaneous* counted
as *Other* — and no budget line had that other name, the charge sat in Unplanned and **would not
leave**. Choosing a budget line for it appeared to work and changed nothing, with no error.

Picking a line now works for these too. The row also tells you when an alias is what put it
there, since that case looked identical to "no budget line exists yet" while needing a different
fix. And assigning spending back to a line of its own name clears the alias instead of leaving a
pointless one behind.

## 0.9.7

**Fixed: your budget stopped syncing between devices — and one device could overwrite the other**

This is the important one, and it was losing work.

When a device fell behind, it was stopped by a dialog asking whether you wanted to download a
safety copy before "moving to server-backed storage" — a move that device had made long ago. Until
somebody answered it, **that device neither received changes nor sent its own**. Two of the
dialog's three answers then abandoned the update entirely, including the recommended one whenever
the download did not start, which is what happens inside the Home Assistant app. So clicking it did
not help.

What followed is how the work was lost: the device showed a budget missing whatever you had added
elsewhere, you re-added it by hand, and that made this device the one with unsaved changes — which
the app always sends rather than replacing. Your older copy won, and the other device's line was
gone.

A device that is simply out of date now just catches up, with nothing to answer. The safety-copy
offer still appears where it belongs: the first time a device moves your plan to the server.

**Sinking funds kept working throughout** because they are stored differently — which is exactly
why the budget looked like the broken part when it never was.

**Fixed: the Actuals account went back to the top of the list on every refresh**

It now remembers the account you last logged from. And when there is nothing to remember it picks
a spending account rather than whichever name happens to sort first — which for most people was a
credit card.

**Clearer: adding an account on the Invest tab**

"Add an account, or include one from your Actuals" was one heading over two opposite actions. They
are now named separately — creating an account this app has never seen, or including one you
already track — and each says what actually happens. Including an account creates nothing; it just
starts counting toward your net worth.

## 0.9.6

**Fixed: your bonus was missing from AGI and MAGI**

This is the important one. A bonus is ordinary W-2 wages, but it was left out of both AGI and your
Roth IRA MAGI — so a $150,000 salary with a $30,000 bonus reported a MAGI of **$150,000** and told
you that you could put **$7,500** into a Roth. Your real MAGI is $180,000, above the $168,000
phase-out, and the correct answer is **$0**. Contributing on that advice costs 6% a year in IRS
excise until it is unwound.

The same omission also **undercharged NIIT** whenever there was a bonus.

**New: expected bonus, and the bonus you actually received.** A bonus is a guess until it is paid,
and the number that decides Roth eligibility should not stay a guess. Enter what actually landed
and your MAGI settles on it; leave it blank and your estimate keeps driving the figure, and the
page says which of the two it is using. Blank means *not yet* — a bonus that was cancelled is
entered as **0**, and that correctly gives your full contribution room back.

**The bonus now sits inside Summary** rather than in a card of its own, with a rule between each
section. It moves your MAGI, so it belongs beside it — its tax is still shown separately, because
it is still taxed separately and is still not part of take-home.

**Fixed: scheduled paycheques claimed each other's money**

Three paycheques that share a category — say $850 to one account, $1,130 to another, $200 to a
third — each counted **all three** arrivals. Every one of them reported $2,180 arriving against
its own smaller plan, and accepting that figure stored $2,180 as the plan for each.

Each schedule now recognises only its own payments. Where several schedules share a category, the
account tells them apart; a payment you typed in by hand still counts, as before.

**New: Undo on an accepted amount.** Accepting a figure was permanent — there was no way back from
inside the app. Any occurrence you have accepted now has an **Undo** beside it that puts the
scheduled amount back. If your paycheques are showing a plan of $2,180, that is the button.

**Fixed: two budget lines with the same name shared one bill**

Two lines both called "Savings" — one to Fidelity, one to Ally — became a single recurring bill,
and there was no way to give them different payees because the payee box only appeared *after* a
bill existed. The payee now belongs to the line and can be named first, so lines that share a name
stay separate bills.

## 0.9.5

**New: a Roth IRA line on the Budget, and you can put it where you want**

A Roth IRA is the one contribution on the Tax tab that payroll does **not** deduct — the money
lands in your account and you have to move it yourself. It showed up only in the read-only "by
bucket" summary, never in the list where your actual lines live, so there was nothing to remind
you.

There is now a **Roth IRA** line in the budget list, marked *not payroll-deducted — you move this
one*. Drag it by its handle into any bucket or group to file it with related things; drop it in
the empty space below the last bucket to send it back to standing on its own.

**It changes no number.** The contribution is already counted once, and the line is deliberately
outside the totals — a bucket holding it says so in its header ("plus $625.00 from Tax tab, not
allocated") so its subtotal still reconciles with the rows you can see.

**Fixed: a promotion could silently discard the promoted account's plan**

When one of your linked logins is made the household owner, whichever plan was edited most
recently wins — that was the intent in 0.9.3, and it worked whenever the two plans were saved more
than a second apart. Saved within the **same second**, the comparison could not tell them apart
and quietly kept the wrong one, while the promoted account's browser carried on showing the other.
Two devices, each certain it was right, and the next save overwrote one of them.

Timestamps are now recorded to the millisecond, so "most recently edited" is always decidable.
Separately, a promoted browser no longer carries its old version number into the new account — it
asks the server instead of assuming the two agree. **The displaced plan is still kept**, never
deleted.

This also ends the *"your plan replaced a newer server version"* message repeating on every login.

## 0.9.4

**Fixed: the "your plan replaced a newer server version" warning would not go away**

0.9.3 made two linked logins share one plan, but left a stale pointer in each browser — and the
only way to clear it was a console command, which is not available inside the Home Assistant app.
So the warning kept appearing on every login even though the plans were already in sync.

The app now sorts this out by itself. When an account is made the household owner, the server
records it, and the browser is *told* rather than left to guess. A browser holding a pointer to
the old scope recognises it as its own and re-points; one holding a pointer to somebody else's
still refuses, which is the case that protects a second person on a shared browser from having
their plan overwritten.

**Nothing to run.** Update, open the app, and the warning stops.

**New: filter the ledger by more than one thing at a time (Actuals)**

Category, tags, account, bucket, flow and shared/solo are now six separate menus. Ticking two
tags shows **more**; adding an account as well shows **less** — and a chip row spells the whole
sentence out, "Tags: Golf or Travel and Account: Amex", so there is never a filter quietly
applied that you cannot see. Each option carries a live count of what it would give you given
everything else you have picked, so an empty combination announces itself before the click.

Previously these were mutually exclusive by accident: picking a card silently discarded a tag
filter whose chip was still on screen claiming to be active.

**New: filter your remembered payees (Setup ▸ Payees)**

The payee list had a search box, which answers "where is Amli?" and nothing else. It now has the
same six-menu filter, built around the questions the list actually gets asked:

- **Missing** — which payees still have no category, no tags, or no bucket. This is the one that
  turns a long list into a short to-do list.
- **Last used** — last 3 months, 3–18 months, over 18 months, never. The over-18-months band is
  the same line the row's own "stale" mark uses, so the two can never disagree.
- **Source** — corrected by hand, or learned from your history.
- Plus bucket, category and tags, for finding the batch you meant to fix.

The search box and the menus narrow the same list together, so the counts always match what is
on screen.

## 0.9.3

**Fixed: two linked logins were not sharing the same plan**

You link a second login so both accounts are you — same budget, same transactions, either one can
make edits. That worked for everything stored on the server, but not for the tax and budget plan.

The cause: when an account is made the household owner, its scope changes — and its own saved plan
was left behind under the old one. Nothing read it again. Meanwhile the app kept reporting *"your
plan replaced a newer server version"* on every save, which was true and useless, and nothing ever
settled.

Now the plan comes with the account. If both sides have one, **the more recently edited plan
wins** — and the other is kept, never deleted, so nothing you typed is lost either way.

**If you are already in this state:** ~~run `localStorage.removeItem('itc.profile.meta')` in the
browser console and reload.~~ **Superseded by 0.9.4** — the app clears the stale pointer itself
now, and there is nothing to run. (The console is not reachable inside the Home Assistant app,
which is what made this instruction useless where it was most needed.)

**Your transactions were never affected.** Anything logged from either login has always landed in
the same ledger and both accounts see all of it — that half was working as designed, and there is
now a test pinning it so it stays that way.

## 0.9.2

Repairs to the Job change card. Everything here was broken by 0.9.0 and is fixed now.

**Fixed: a cleared Job change card filled itself back in**

Clear the card, touch anything on the Tax tab, and it repopulated from storage a moment later.
It stays cleared now.

**Fixed: typing in the card moved your budget**

The card's promise is that nothing leaves it until you press **Apply to my Tax inputs** — but a
half-typed salary was already moving the Monthly base on the Budget tab. Only an applied change
moves it now.

**Fixed: a job change that arrived late showed no banner**

If the data landed after the app had started — a first load on a new device, or a sync that
resolved a moment late — the card stayed blank and the "your take-home becomes…" banner never
appeared.

**About this release:** Chrome is working again on the build machine, so the full browser suite ran
for the first time since 0.8.9. It found all three of the above. They were shipped in 0.9.0 and
0.9.1 without it.

## 0.9.1

Scheduled money reads properly on a narrow screen, its counts add up, and a variable bill can be
accepted for what it actually was.

**The bill's name no longer disappears**

On a narrow panel the rows lost the one thing that says which bill they are — `15 Tue · $850.00 ·
due in 11 days` and nothing else. The name always has room now, and the layout folds when the
*panel* is narrow rather than only when the whole window is.

**"Came through" now means one thing**

The count said seven had come through while the list could only show five. A bill found in your
ledger but well off its planned amount is neither settled nor still to come, so it has its own
term now:

    23 in September · ✓ 5 came through · ≠ 2 off plan · ⌛ 16 still to come

**Accept the difference**

Bills marked *amount varies* are a guess by definition. An off-plan row now has an **Accept**
button: it records what actually landed as that month's plan, the row settles, and **next month is
untouched**.

**Fixed: shared bills read as wildly under plan**

Rent showed *"$749.00 under plan"* every month — your share compared against the whole bill. Both
numbers were right; they were answering different questions. The plan is now converted to your
share before it is judged, read fresh from your shared budget so a renegotiated split moves it too.

**Fixed: confirming a bill did nothing until you left the screen**

Confirming refreshed the list before fetching the transaction it had just created, so the row kept
its old state until you switched tabs and came back.

**Upcoming bills fold away**

Fifteen bills you cannot act on yet, sitting above the ones you can, buried the rows that wanted a
decision. They collapse behind *"15 still to come — show them"*. Anything due **today** stays
visible, because you can still act on it.

## 0.9.0

Your budget now follows the paycheck you are actually getting, and a job change no longer loses it
on a refresh.

**Fixed: applying a job change, then refreshing, quietly wrecked the budget**

Your Monthly base reverted from **$9,871** to **$6,972** — the old job's figure — and a balanced
plan started reading **Over by $2,838**. Worse, it did not just display the wrong number: it
*saved* it, and synced it. The base is safe across a refresh now.

**The base is the cheque you are actually getting**

A job change does not change your pay once — it changes it in stages, as each deduction starts. The
budget followed none of that; it used one blended figure that matched no payslip.

Now it tracks the stretch you are in, and says which one:

- **Sep 1 – Nov 29** · $5,086 a payday → **$10,172/mo**
- **Nov 30 – Dec 31** · $4,650 a payday → **$9,300/mo**
- **From 1 January** · the level rate, once the catch-up is over

The label reads *"from Job change — this stretch of paychecks"* rather than claiming your new job
is settled when it changes twice more before December. Before the new job's first payday it still
uses your current job, because that is who is still paying you.

**The Roth IRA appears on the paycheck table**

It is not a payroll deduction — an IRA comes out of your bank after the money lands, so it can
never be a withholding line. But your plan commits **$938 a payday** to it, and the table stopped
before saying so. It now sits **below** "What lands each payday":

    What lands each payday      $5,086
    − Roth IRA (from your bank)   −$938
    Left after the Roth IRA     $4,148

**About this release:** Chrome was unavailable on the build machine, so the browser test suite
could not run. It was verified by 2,235 other tests, by mutation testing, and by hand.

## 0.8.9

**Fixed: “Other voluntary elections” appeared on every tax screen**

The card belongs on **Your taxes**. It was also sitting at the top of **Max out**, **WA vs TX**,
**Tax tables** and **Job change**, where it had nothing to do with what you were looking at. It now
appears on Your taxes only, beside the pre-tax and post-tax cards.

**Fixed: “Progress to FI” appeared on every Invest screen**

The same thing, found while fixing the first. It was showing on **Accounts**, **Next dollar** and
**Projection**. It now sits with **Accounts & net worth**, which is where it logs to — tell me if
you would rather it lived somewhere else.

**The budget table has column headers**

Each bucket’s list now has a header row — **Line · Amount · Flags · Your share** — where before it
had none at all. It reads better, and more importantly a screen reader can now tell the three money
columns apart, which it could not do before. A group like HOUSING does not repeat the row; once per
bucket is enough.

“Your share” names what that last column always meant: for a personal line it is the amount plus
tax and your split, and for a shared line it is your part of the bill. Same question, one label.

## 0.8.8

Scheduled money folds away, and a bill logged from its schedule now matches the same bill typed in
by hand.

**The Scheduled money list collapses**

Sixteen items in a normal September filled the screen. Click the **Scheduled money** heading to fold
the list away; the summary line stays, so the section still tells you *"16 in September · 0 came
through · 16 still to come"* at a glance. Your choice is remembered.

It never folds over a problem: if the month's schedules could not be reached, the warning stays on
screen whatever you last chose.

**Fixed: a logged bill lost its payee and its tags**

Your Rent is billed by **AMLI - Rent**, and that name is what carries the `Housing` tag. A bill
posted from its schedule went in as plain "Rent", which matched none of your saved payees — so it
arrived with no tags at all and did not look like the entries you make by hand.

The recurring section in a budget line's **⋮** menu now has a **Payee** box, filled in from what
you have actually logged for that category. Set it once and every future posting carries your usual
tags.

**Fixed: a shared bill was logged for your share only, with nothing owed**

Rent is $2,140 split 65/35. Logging it from the schedule recorded **−$1,391 with nothing owed**,
where entering it by hand records **−$2,140 with $749 owed by your partner**. The two disagreed,
and the schedule's version was wrong.

A shared bill now stores and shows the **whole bill**, and logging it records your partner's share
as owed — the same shape as your manual entries. Your own cost is unchanged at $1,391; it is simply
worked out the same way in both places now.

**The split is read fresh every time.** If you renegotiate a shared line, the next posting uses the
new split without you having to touch the bill.

**Worth checking once:** any recurring bill you set up before this release still holds the old
figure. Open its **⋮** menu to see the amount and set its payee.

## 0.8.7

The budget row is a readable width again, and a line's name now sits next to its number instead of
most of a screen away from it.

**The row no longer stretches to fill the window**

There were **838 pixels of empty space** between a line's chips and its total — the same 838px
whether your window was 1500px or 1900px wide, and still 538px at 1100px. The row was stretching to
whatever width it was given, so the two things you actually read together, the name and the amount
it costs you, ended up at opposite ends of it.

The row now holds a fixed, comfortable width, and the gap is **12px on a line with tags, 188px on
one without**. It is the same width on a laptop and on a large monitor, so the budget looks the
same wherever you open it.

**Longer names fit**

The name box grew from 150px to 270px. Names like "Health insurance premium" and "Youtube Premium
Family" were being cut off before; they fit now.

**Numbers line up with the totals above them**

A bucket's total and a group's subtotal each sat 8px to the right of the column of numbers beneath
them — close enough to look almost right, which is worse than looking wrong. All three now sit on
one line. Grouped lines like the ones under **HOUSING** stay on that same column too.

**Shared lines read more quietly**

- Every shared line was labelled `HOUSEHOLD` even though its tinted background and its "You + …"
  line already said so. The badge is gone; nothing is lost and the row is calmer.
- A shared line whose partner has not set a name showed a long string of letters and numbers where
  the name should be, which spilled over the amount beside it. It now reads **"You + your
  partner"**, which is what it was always meant to say.
- Shared lines were slightly different heights depending on how long that label was. They are all
  the same height now.

## 0.8.6

Shared expenses now behave like every other budget line — including being set up as a recurring
bill, which they could not be at all before.

**A shared line is a budget row again**

Since 0.8.4 a shared line had been rendering with more cells than the budget table has columns.
The visible result: the shared line's numbers sat under the wrong headings, and *every* line in
that budget — shared or not — was squeezed into about half the width available, with a wide empty
band down the right-hand side. Both are fixed. Shared and personal lines now sit on exactly the
same six columns.

**The ⋮ menu reaches shared lines**

- **Recurring bill.** Tick it on a shared line and pick the day, exactly as on a personal one. The
  bill is booked at **your share**, not the whole amount — an $800 grocery line split 50/50 is a
  $400 bill in your forecast, so your partner's half is never counted as money leaving your
  account.
- **Edit** moved into the ⋮ menu, so every row on the budget now has one place for its actions
  instead of a link on some rows and a menu on others.
- The menu **states** the split, the whole bill and the sales-tax setting, but does not let you
  change them from the row — those are agreed with the other person and still change only through
  the shared editor's Save.

**Also fixed**

- The household-only block (shared lines in a category you have no bucket for) was sizing its
  columns independently of the rest of the budget. It lines up now.
- Cancelling a shared edit dropped keyboard focus to the top of the page.

## 0.8.5

Three fixes to the budget line's **⋮** menu, all of them things 0.8.4 got wrong.

**The name and amount sit at the left of the row again**

In 0.8.4 the budget line's name and amount drifted far to the right, leaving a wide empty gap where
the name should start. The row now reads left to right the way every other list in the app does.

**Opening the ⋮ menu no longer throws the page**

Clicking **⋮** jumped the page — nearly a thousand pixels on a long budget — so the line you were
working on vanished off the screen at the moment you were trying to act on it. The page now stays
exactly where it is.

**The menu opens upward when it would fall off the bottom**

On a line near the bottom of the screen the menu opened downward into empty space, so the controls
were partly out of view. It now opens upward when there is not room below. This was hidden until
now by the page jump above: the jump happened to drag the menu into view as a side effect.

**Also fixed:** 0.8.4 shipped without the menu's own styling — it was deleted by accident along
with the old recurring list it sat next to. The menu worked, but it was sized and positioned by
fallback rules rather than its own, which is what put it off the bottom of the screen.

## 0.8.4

Set a bill up on the budget line itself, and a fix for recurring bills that quietly went missing
when you renamed something.

**Recurring bills live on the line now**

- Open the **⋮** menu on any budget line and tick **Recurring bill**. Pick the day it posts — and
  the list now includes **last day of the month**, which the old screen could not offer at all,
  even though Rent, Water/Sewer and Trash are all exactly that.
- The line then shows a small **due 9th** tag beside its other tags, so you can see at a glance
  which of your budget lines are bills.
- **The separate "Set up recurring" list is gone.** It listed all 23 of your budget lines a second
  time to do a job the line itself can now do.

**Fixed: renaming a budget line lost its bill**

If you renamed a line — "Electric" to "Electricity", say — the recurring bill you had set up on it
was left behind, pointing at a name that no longer existed. The line then looked like it was not a
bill, so ticking it again created a **second** bill, and both kept being checked against your
ledger every month.

Renaming now carries the bill with it. If you rename a line onto the name of another line that is
already a bill, it says so rather than quietly merging the two.

**Worth checking once:** if you have renamed any budget line since setting it up as recurring, look
at **Scheduled money** for a duplicate or for a bill whose name no longer matches a budget line.
This release stops it happening again but does not clean up anything already split in two.

**Also**

- The budget row is quieter: the split and the sales-tax tick moved into the ⋮ menu, and a line
  only shows a tag when there is something to say.
- The "Not scheduled this month" list lines up properly.

## 0.8.3

The budget rows are quieter, and the recurring list tells you the truth.

**Budget lines**

- Each line now carries a **⋮** menu holding the things you set once — the split, the sales-tax
  tick, **Share…**, a link to the recurring setup, and Remove. The row keeps the two things you
  actually change: the name and the amount.
- **"All me (100%)" is gone from every row**, because it was saying the same thing on nearly all of
  them. A line now shows a small tag *only when there is something to say* — `+tax`, or `Your 65%`
  when it is shared. An ordinary line says nothing at all.
- The columns line up across every bucket for the first time.

**Recurring bills**

- The list is aligned: the amount and the due-day box sit in the same place on every row, whether
  or not the line is ticked.
- **Fixed: the ticks could be wrong on the first visit.** The list was drawn *before* the app had
  loaded which bills are already set up, so it could show boxes unticked simply because it had not
  finished asking. It now waits for the answer.
- **Fixed: if that load failed, it said "none of your bills are recurring"** — presenting a
  connection problem as a fact about your money. It now says it could not load, and offers a
  **Try again** that works. (The button was there before; it was wired to the wrong kind of event
  and did nothing.)

## 0.8.2

Sinking funds work the monthly out for you, what the app remembers about your payees has a proper
home, and the app now agrees with your calendar about what day it is.

**Fixed: one evening a month, the app was a day ahead of you**

On the last day of each month, from about 7pm onward, several parts of the app were reading the
date in UTC rather than in your own time — so they believed the next month had already started.
None of it was visible unless you happened to be using the app that evening:

- The **account trend line** drew a point for a month that had not happened yet, using today's
  balance.
- **Ventures** showed next month's (empty) figures instead of the month you were in.
- A **scheduled payment** saved that evening was dated into the next month, so the one due *today*
  did not appear in the list at all.
- The **quick-add** form filled in tomorrow's date.
- The **FIRE** tab quietly used a less accurate net-worth figure.

All of it is corrected, and there is now a check that stops it coming back — which matters here,
because this only ever went wrong on one evening in thirty and looked perfectly fine the rest of
the time.

**Sinking funds do the arithmetic**

- Put in a **Target** and a **By** date and the **Monthly** fills itself in, with a line saying how
  it got there: *"$53.00 by Aug 31, 2027 is 12 months away — filled in from there."*
- Tick **tax** and it adds your **Local sales tax** from the Budget tab — one rate, set in one
  place, the same tick as a budget line item's.
- A yearly fund counts to its **next** renewal. A membership anchored on 31 August, looked at in
  August, is twelve months away — not due today.
- **If you type your own monthly, nothing overwrites it.** The line then says so: *"you have
  changed the monthly by hand, so it is left alone."*
- If there is nothing to divide by — no date, or a one-off already due — it says nothing rather
  than inventing a figure.

**What the app remembers about your payees**

- Moved from a collapsed panel on **Actuals** to its own section under **Setup ▸ Payees**, where it
  is simply visible instead of hidden behind a lid.
- On a wide screen it now has proper columns and a heading, so you can read down the list instead
  of reading every row twice. On a phone it keeps the layout it had.
- Each payee shows **when you last used it**. One you have not spent against in over eighteen
  months is marked — that is a rule the app is still applying confidently to something you may have
  stopped paying for. A yearly membership is *not* marked, because eleven months is normal for one.
- Over eight payees you get a **find** box.
- When you type a payee while logging, the hint now offers **"Change what it fills in"** — it takes
  you straight to that payee's row rather than to the top of the list.
- If the list cannot load, it says so and offers **Try again**, instead of claiming you have no
  payees.

## 0.8.1

Shared bills now split themselves whichever order you fill the form in.

**The partner's share**

- When you type a payee the app already knew — "rent" — it now fills in your partner's share from
  your shared budget's own split, the same as picking the category by hand does.
- **This depended on the order you filled the form in, and the natural order was the broken one.**
  The amount box sits above the payee box; filling them top to bottom meant the split was skipped
  and the partner's share stayed empty. Filling the payee first happened to work. Both work now.
- **It uses the split as it stands today, every time.** Change Rent from 65/35 to 70/30 in your
  shared budget and the next rent you log uses 70/30 — nothing remembers the old figure, so there
  is nothing to go back and update.
- **A figure you type yourself is still never overwritten.** The note then says so: *"you have
  changed this one by hand, so it is left alone."* The month where the usual split does not apply
  is exactly the one that must not be quietly corrected.

**Worth knowing it is there:** you can correct what the app remembers about any payee under
**"What the app remembers about your payees"** on the Actuals tab — the bucket, the category and
the tags. Changing one only affects what happens next, and it offers to re-file what is already
logged if you want that too.

## 0.8.0

Mostly work you cannot see: the app now proves it does what it already did.

**Printing**

- Printing from the **Setup** tab now lays out in a single column like every other tab. It was the
  last one still printing at its on-screen multi-column width, which cut content off the page.

**Everything else in this release is internal.**

There are no other changes to how the app behaves. This round went back over older entries where
the app was already correct but nothing in the test suite would have noticed if it stopped being
correct — the second-earner (spouse salary) handling, and the Roth-eligibility figure that comes
from the Tax tab. **15 new automated checks** now cover those two, and each one was verified by
deliberately breaking the app and confirming the check fails. Three more cover the printing fix
above. A separate defect in the test tooling itself, which could let a check quietly pass while
inspecting stale data, was also fixed.

That is worth a release on its own: those are the parts that decide what your paycheque and your
Roth limit look like, and until now they were correct by luck of nobody touching them.

## 0.7.14

Everything else that comes out of your paycheck, and a parked what-if you can throw away.

**Other voluntary elections**

- A new card on the Tax tab for the deductions that did not have a home: a **legal plan**, and an
  **other** line for everything else as one figure.
- Each one asks how it is taxed, because that is the only thing the sums need and it is not
  something the app can work out from a name:
  - **Post-tax** — no tax saving. This is the default, and it is the right one for a legal plan:
    the exclusion that would have made it pre-tax was repealed in 1992, so treating it otherwise
    would show you a saving you do not get.
  - **Pre-tax §125** — comes off federal *and* Social Security/Medicare wages, like your medical
    and dental premiums.
  - **Pre-tax deferral** — comes off federal wages only; Social Security and Medicare are still
    owed, exactly as they are on your 401(k).
- On $1,200 a year those three answers differ by real money, which is why it asks rather than
  guesses.

**You can now discard a parked what-if**

- A parked what-if offered only **Resume**. The only way to be rid of one was to resume it and
  then leave without keeping it — entering the very thing you were trying to get rid of.
- There is now a **✕** beside Resume. It asks first, and says plainly that the changes in a parked
  what-if are not saved anywhere else, because they are not.

## 0.7.13

The What-If menu works on a phone, and an edit made at the wrong moment is no longer lost.

**The What-If menu on a phone**

- It was being drawn at the width of the button that opens it — about 98 pixels on a phone. Every
  heading wrapped onto three lines, and the **delete** control on each saved what-if was pushed
  out of the row entirely. It had always been there; there was no room to show it.
- It is now a full-width sheet at the bottom of the screen, where your thumb is. Each saved
  what-if shows **Open**, **Rename** and **✕** to delete it, all large enough to hit, and the list
  scrolls inside the sheet however many you have.

**Fixed: an edit made while the app was updating from your other device could be lost**

- When your plan arrives from another device the app repaints the screen with it. Anything you
  changed during that half-second was treated as part of the repaint rather than as your edit, so
  it was never saved and never reached your other devices — silently, and it did not come back on
  a reload.
- Your edit is now kept and applied once the repaint finishes. It is newer than what arrived, so
  it wins.

**Also in this release, for anyone updating from 0.7.11**

- The "Moving to server-backed storage" message no longer appears for household members at all —
  it offered a safety copy they had no way to restore, and closing it quietly stopped that device
  syncing. If you are the owner and you close it, the app now tells you the device is not syncing
  and gives you a button to start.
- The Roth IRA limit on the Job change card is worked out for the blended year you are moving to,
  not the one you are leaving. It could previously refuse you a contribution you were entitled to
  until you pressed Apply.
- Correct what the app remembers about a payee; see your investments broken into their parts; and
  a "from January" column on the job-change paycheck table so the catch-up rate is not mistaken
  for your new normal.

## 0.7.12

Correct what the app learned about a payee, see what your investments are made of, and a
Roth IRA cap that answers for the right year.

**You can now fix what the app remembers about a payee**

- When you type a payee it fills in the bucket, category and tags you used last time. Until now
  there was no way to correct one — and the reason is worth knowing: those presets were never
  stored anywhere. The app worked them out from your own history each time, taking the most common
  combination. So a single unusual entry — groceries bought on a trip, tagged both *groceries* and
  *travel* — quietly became that shop's permanent default.
- Under **What the app remembers about your payees** (in the transaction card) you can now see
  every one of them, corrected or not, and change the bucket, category and tags on any.
- **Correcting one changes what happens next. Nothing already logged moves.** Those entries were
  reconciled against your bank statement, so rewriting them silently is not something the app will
  do. If there are past entries using the old preset it says how many and offers to re-file them —
  your choice, on a separate button. Split transactions are always left alone.
- Undoing a correction puts the learned answer back. Nothing is deleted; it is worked out from your
  history again, exactly as before.

**Investments on the Budget tab break down into what they actually are**

- The single **Investments (Tax tab)** line is now a total with each part listed under it — 401(k)
  Traditional, 401(k) Roth, Roth IRA, HSA, ESPP, after-tax 401(k) — each labelled *from Tax tab*. A
  vehicle you are not funding does not get a line.
- Investment money from your own budget joins the same list rather than sitting apart from it, and
  leaves the list above so nothing is counted twice. The parts add up to the total; you can check
  it by adding them.
- The Roth IRA line comes from the Tax tab and cannot be deleted here, because that is where it
  lives — one place owns each figure.

**The job-change paycheck table gains a "from January" column**

- Every column on that table is a *catch-up* rate: a year of contribution room packed into whatever
  paydays are left. That makes the last column the one you would naturally read as your new normal,
  and the one figure guaranteed not to be — in January the targets reset and the cheque goes back
  up.
- There is now a final column showing the level rate from January. It carries no dates and adds
  nothing to the year's total, because it is next year.

**Fixed: the Roth IRA cap on the Job change card was answered for the year you are leaving**

- Whether you can pay into a Roth IRA depends on your income, and the card was asking that question
  about your *current* tax figures rather than the blended year it is showing you. It could be
  wrong in both directions — refusing you a contribution you are entitled to, or offering one you
  are not — until you pressed Apply. It now asks for the blended year directly.
- If the tax service cannot be reached, the figure stays as it was and still says which year it
  came from, rather than guessing.

## 0.7.11

Scheduled money is one list, in date order — and two totals on the Tax tab were wrong.

**One dated list, and no bill drawn twice**

- The card used to hold two lists that answered different questions and both looked
  authoritative: a decision tray asking "what has the app not posted?" and a list below asking
  "what has your ledger seen?". A bill you paid and logged by hand appeared in both at once. That
  is why the same bill could show up twice.
- There is now one list, **in date order, one row per payment date** rather than per rule. Each row
  carries the date, what was paid against what you planned, and everything you can do about it —
  confirm it, log it, skip it, edit the rule or delete it.
- A **Today** line separates what has already come round from what is still ahead, and bills that
  came through close to plan fold away behind a single line so the ones that need you are not
  buried. Nothing is hidden that disagrees with your plan.
- Rules with nothing due this month — a paused one, or a yearly bill falling elsewhere — move to
  **"Not scheduled in <month>"**, where they keep their edit and delete. Nothing lost its controls.
- **Your share, not the whole payment.** A bill you split with a partner is now measured against
  your plan on the half you actually pay. Rent at $2,140 with $856 owed by your partner reads
  *$116 under* a $1,400 plan — not *$740 over*, which is what comparing the whole payment said.
- Every button on these rows is now big enough to hit. They were 21 pixels; the accessible minimum
  is 24, and on a phone they are 44.

**Fixed: the Pre-tax and Post-tax totals added a percentage to a pile of dollars**

- The figure in the top-right corner of each card was summing what is *typed* in every field. A
  401(k) entered as a percentage holds "12", meaning 12% of salary — and 12 was being added as
  twelve dollars. Pre-tax read **$117** where it should read **$8,505**; post-tax read **$7,506**
  where it should read **$11,700**. The card was printing the right figure two lines below the
  field it was mis-reading.
- The same fix corrects something you would have hit later: a medical, dental or vision premium
  entered *per month* was being counted once instead of twelve times.

## 0.7.10

Your plan comes back on its own if a device loses part of it.

**A device could show the starting defaults while your real plan sat safe on your account**

- Tax and budget would read as though you had never filled them in — on one device, while your
  shared expenses, transactions and accounts stayed perfectly correct on that same screen, and
  your other devices were fine. Closing the app and reopening it did not bring anything back.
- Nothing was ever lost. Browsers are allowed to clear part of a site's saved data on their own —
  a phone low on space, or tidying up a site you have not opened in a while. This app could not
  tell the difference between "this device is up to date" and "this device is up to date except
  most of it is gone": it compared version numbers, they matched, so it left well alone.
  Permanently, and without saying anything.
- It now checks what your account actually holds against what the device actually has. If the
  device is short, it restores your plan on the next load and tells you it has.
- It repairs itself on purpose, because in the Home Assistant app there is no cache for you to
  clear. A fix you have to carry out yourself is not a fix on the device this happens on.

**And a damaged device can no longer overwrite the good copy**

- The worse half, which nobody reported and which was found while fixing the first: a device
  missing part of your plan would send that partial copy up to your account the next time you
  changed anything, replacing the complete one. A local problem you could have recovered from
  would have become a permanent loss. It now refuses to send, keeps your edit, and restores
  instead.

**Reset still means reset**

- Clearing the Max-out planner on purpose looks identical, from the outside, to a device losing
  that data by accident — the same key missing in the same place. The app now records that you
  meant it, so a reset still reaches your other devices instead of being helpfully undone.

## 0.7.9

The Job change card now shows what actually lands, and when it changes.

**Your new paycheck, one column per stretch of the year**

- A new job rarely opens its benefits on day one. The HSA might start after a month and the
  401(k) after ninety days, and until this release the card only told you the *year* — which
  averages away the fact that your first few cheques are the biggest ones you will see and the
  easiest to mistake for your new normal.
- Under **Your year, blended** there is now a payslip table with one column for each shape your
  remaining paycheck takes: nothing deducted yet, then one bucket running, then both. Each
  column says which deductions are on, the dates it covers and how many paydays fall inside it,
  and each row is a real payslip line down to **what lands each payday**. A footer multiplies
  each column out, and the caption gives the cash total for the rest of the year.
- A bucket you are putting nothing into does not get a column. Elect neither and you get one
  column, because every remaining cheque really is the same.
- If the plan asks for more than the cheque can carry — catching a whole year of 401(k) room in
  two December paydays, say — the table says so with the real negative figure rather than
  rounding it away. That is a finding, not a rendering error.
- A bonus and a Roth IRA are deliberately not on it: one is a separate cheque, the other comes
  out of your bank. Neither is withheld from a payday.

**Fixed: the "What you elect today" box could silently break your budget**

- That field is dollars *per paycheck* — its own unit says so. One place was reading it as a
  percentage, so typing $500 there described a deferral five times your salary. The effect was
  not a wrong number on screen but a missing one: the Budget tab's job-change banner and its
  budget base both quietly disappeared. If you have ever filled that box in and wondered where
  the banner went, this was why.

## 0.7.8

A shared-expense group was reporting nothing.

- **A group made only of shared lines showed a $0.00 subtotal.** A "Housing" group listing six
  shared lines worth $847.70 reported zero, while the bucket heading directly above it counted
  them correctly — two figures an inch apart, disagreeing by the whole contents of the group. The
  group subtotal was adding up only the lines you type in; shared lines reached the bucket by a
  different route and never reached the group they sit in.

  The bucket total was right before this and is unchanged by it. That is deliberate: shared lines
  are counted once, by the bucket, and the group subtotal now reports them without adding them a
  second time.

## 0.7.7

Your budget now knows about your job change, and two numbers it had been quietly getting wrong
are right.

**The budget follows the job change**

- Enter a job change and press **Apply**, and the Budget tab now says what is coming: *"From
  September 7 your monthly take-home becomes $9,190 — up $1,635/mo on $7,555 at your current
  job."* Both figures are one month at one job, so the difference is the one you would actually
  feel. Before the start date your budget stays on the money that is still arriving; on the day,
  it switches, and the banner retires itself.
- **Apply no longer costs you your take-home.** Apply rewrites the Tax tab as the *blended year* —
  the old salary and the new one averaged across twelve months. That is the right figure to file
  taxes on and the wrong one to spend, and it was what the budget was being planned against. On
  one real setup it reported being $1,226/mo over budget purely because of this. The take-home you
  had before Apply is now kept, shown on the Job change card, and editable if it is not right.
- Nothing leaves the Job change card until you press Apply. Typing in it used to move the budget
  and pop the banner before you had committed to anything.

**Paychecks are counted now, not estimated**

- Contribution targets are worked out per paycheck, so they depend on how many paychecks are left
  in the year — and that count was a fraction of the year rather than a count of real paydays. It
  was **low by one on 319 of 365 possible start dates**, never high. A target spread over too few
  paychecks makes every paycheck too big: on one real setup the 401(k) figure was **100% too
  high**, the HSA 20% too high.
- Paydays are now counted on your employer's calendar, including the ones paid early because they
  land on a weekend or a federal holiday — and the 1 January cheque that is really paid on 31
  December, which belongs to the earlier tax year. The card says which schedule it assumed.

**Also**

- **Progress to FI**: log your net worth over time against your FIRE target and see the gap close.
- California is gone from the tax engine. It was never finished, and a half-built state is worse
  than no state — selecting Washington could land you on California's numbers.
- Filing status is now enforced by the engine itself, not just the screen.
- Keyboard and screen-reader users get proper landmarks and a skip link; several checkboxes that
  announced nothing now have names; the smallest tap targets have grown.
- The round-up amount is stated once per bucket instead of twice, and the line-items caption no
  longer stops two thirds of the way across the card.

## 0.7.6

The Budget tab lost a screen it should never have had, and the bills you track moved onto one
engine instead of two.

**A screen that kept a second set of books is gone**

- The **Basis** screen has been removed. It asked you to type in your take-home, 401(k), HSA,
  premiums and gross income — numbers the Tax tab already works out. On a fresh install three of
  those six were wrong before you touched anything: it claimed a take-home of $120,000 against a
  computed $90,659, a 401(k) of $24,500 against $15,000, and health premiums of $3,600 against
  nothing at all. Those four figures added together were the "After-tax base" the frameworks were
  measured against, which is why the same tab could show you 29% in one place and 23.9% six inches
  away. The targets are now computed from your Tax tab directly, and a line at the top of
  **Framework targets** says exactly what they were computed on.
- **Your employer match was wrong, and it was wrong in the direction that costs you money.** It
  divided by the gross income typed into that screen rather than your real salary — reporting
  $5,400 a year of free money where the truth was $4,500.
- The three settings on that screen that were genuinely yours — *Other investments* and the two
  employer-match terms — moved to **Settings ▸ Budget rules**. *Income base* moved next to the
  framework targets it applies to.

**Where a gross dollar goes**

- A new bar at the top of **Budget summary** shows what happens to your pay before the budget
  starts: tax, investments, needs, wants, and what is left. Spend past what you earn and it marks
  the point where your pay ran out.

**The Budget tab reads as one thing now**

- The settings above your buckets sat at four different heights and three different left edges.
  They are one row. Two paragraphs of grey text that stood between the heading and the first
  control are gone — one of them described the table further down and now sits with it.
- **Split presets** and **Split by income** moved to **Settings ▸ Budget rules**. The `%` picker on
  each budget line is unchanged and now offers *Manage presets…* so you can get to them from where
  you are standing.

**Your monthly base tracks your income, visibly**

- It is locked to your Tax take-home and says so. Click the lock to enter your own number — for
  contract income, a partner's share, or a month you know will be short — and it says *"Your number
  — not tracking Tax"* until you click it back. Before this, one keystroke detached your budget
  from your income permanently, nothing on screen said so, and the only way back was a function
  with no button. Your choice now survives a reload, which it never did.

**Two savings rates that looked like rivals**

- They measure different things and now say so: **Investing** is what your plan does, **Payroll
  savings rate** is what your paycheck already did before you touched a dollar. No number changed.

**Bills you track**

- **The bills ticked in "Set up recurring" were being saved somewhere the Scheduled Money surface
  could not see.** Anything added after the app gained scheduling lived in the old list only. Both
  now write to the same place, and the month's came-through / pending / missing check is computed
  from it.
- **A bill with no account said "That one is already logged" when nothing had been logged.** Every
  bill carried over from the old checklist was in that state. It now says what is actually wrong
  and offers a button to fix it.
- A rejected edit to a schedule used to report success and quietly discard your change.
- When the app cannot reach the server it now says so, instead of telling you that you have nothing
  scheduled.
- Accounts with no starting balance no longer draw a twelve-month history that never happened.
- An automatic payment that cannot post now tells you, instead of failing quietly every month.

**Budget round-up**

- Deleting a bucket used to move your round-up into a different one — of a different type — with
  nothing saying so, while the picker went on naming the old one.

## 0.7.5

The FIRE tab grew up, the app stopped hardcoding the tax year, and three defects went with them.

**FIRE**

- **Your FI targets are now yours to define.** Lean and Fat used to be fixed multiples of your own
  spending — which is not how anyone actually uses those words. A target called "Fat FI" that works
  out to $61,000 a year of spending is not fat by any published definition. You can now set each
  target as a multiple of your spending **or** as an absolute figure, rename them, add your own
  (Chubby, Barista, anything), and give any one of them its own withdrawal rate. Each tile now
  shows the spending level it represents, so the label and the number can't disagree.
- **Barista FI.** Give a target some part-time income and it only asks the portfolio to cover the
  rest.
- **"Coast to age" is now separate from "Target FI age."** They were one field answering two
  different questions. Coasting to 45 and coasting to 65 differ by more than double, and only you
  can say which you meant.
- **The withdrawal rate says where it came from.** Instead of a bare 3.5%, pick a published basis —
  Morningstar, Bengen, the Trinity shorthand, Early Retirement Now, and others — and see the
  conditions attached to each one: what horizon it assumes, what chance of success it targets, and
  that every one of them is quoted before fees and taxes. Plus a line telling you what your own
  retirement age implies, since almost every published rate assumes a 30-year retirement.
- **Healthcare and income thresholds.** Before 65 there is no Medicare, and the credit that pays
  most of a marketplace premium vanishes entirely one dollar past 400% of the poverty line. The tab
  now shows what a given retirement income costs you: the premium, the credit, how much room you
  have before the cliff — and, because Texas has not expanded Medicaid, a warning if you plan your
  income *too low* as well as too high. It also shows how much you can realise in long-term capital
  gains at 0%, which here is 0% all-in.
- **The tab now tells you what it does not model** — the pre-65 healthcare gap, retirement taxes,
  sequence-of-returns risk — instead of computing those notes and discarding them, which it had
  been doing since the tab shipped.
- The projection cone is now labelled a **sensitivity range, not a probability**. It re-runs one
  projection at plus or minus two points of return. It is not a chance of success.

**Fixes**

- A spend of $0 no longer reports that you are 100% financially independent.
- Budget "Framework targets" and the assumptions lid now show the numbers they actually computed.
- The tax year is no longer written into the app. When next year's IRS figures are dropped in, every
  label and every figure moves together — and a new line under the tax tables tells you which year's
  figures you are looking at and when they were last checked.
- A saved what-if can now use budget strategies you created after starting it.
- **Recurring bills have a "Log it" button.** For a bill that has not arrived yet, it fills the form
  below with the payee, amount, category and date. It never submits — the amount often differs from
  the plan, so you get the last word.

## 0.7.4

One fix, to a lid that would not stay shut.

- **"Framework targets" on the Budget tab now starts collapsed, and stays however you leave it.**
  It is a guide — the 50/30/20 split and its variants — not something you need in front of you to
  read your plan, so it opens as a closed heading you can expand when you want it. Previously it was
  expanded every time you arrived, and closing it did not stick: switching tabs, switching between
  Plan and Basis, or reloading brought it straight back open. Now closing it keeps it closed and
  opening it keeps it open, until you say otherwise.

## 0.7.3

Closes the last two known data-handling defects in the sync layer. Nothing you see changes unless
one of these situations actually happens to you.

- **If your data arrives on a new device and replaces something you had just typed there, the app
  now tells you.** Open the app somewhere it has never run before — a new phone, a fresh browser,
  after clearing site data — and type something in the seconds before your saved plan finishes
  downloading. Your plan still wins, and that is deliberate: this device has nothing of yours on
  it yet, so preferring what is on screen would push a blank app over your real data on every
  device. What was wrong is that the thing you typed vanished with no explanation. You now get a
  notice saying your data arrived from another device and that what you typed was not saved, so
  you can re-enter it. The notice only appears when a person actually typed or clicked something —
  the app quietly saving its own screen while it loads does not trigger it.
- **Paycheck counts no longer depend on your computer's timezone.** Spans that crossed a daylight-
  saving change could be measured a day short, which could report one paycheck fewer than the year
  holds. Checked every start date in 2026 against all four pay frequencies: **no figure changes in
  any US timezone** — the way the dates fall makes it unreachable from there. It was reachable
  from the southern hemisphere, and the same class of error was quietly inflating the new
  per-month figures on Job change by about half a percent, which is fixed too.

## 0.7.2

**Install this one.** It repairs a defect that has been silently switching off multi-device sync
since 0.7.0.

- **Opening the Job change screen killed that device's sync — silently.** The server keeps a list
  of which saved sections it will accept. When Job change was added it started saving its own
  section, and the server's list was never updated to include it. From the first moment you
  touched that screen, every attempt that device made to save your data to the Home Assistant
  server was rejected — **all of it, not just the Job change part** — with no message, no error,
  and nothing on screen to suggest anything was wrong. The device kept working perfectly on its
  own; it just stopped sharing anything with your other devices. Fixed, and the two lists are now
  checked against each other by a test so they cannot drift apart again.
  **Nothing was lost.** The app never marked the data as saved, so it kept trying — the moment you
  update, the queued data goes up on its own.
- **An edit made right after opening the app on a new device could be silently overwritten.** If a
  device had already pulled your data down once and you then changed something, the next sync
  could replace your change with the older server copy instead of sending it — no warning, and the
  change was simply gone. The app now tells the difference between "this device has never synced,
  so the server's copy should win" and "this device is up to date and you have just edited
  something, so your edit must win". Longstanding, not new to 0.7.x.
- **Job change now shows every figure per month and per paycheck.** Each amount carries its own
  rate underneath — and each one is worked out over the period that actually applies to it, not a
  flat division. Your elective cap shows what an uninterrupted year would have taken; "room left"
  shows what it takes across only the paychecks you have left after the waiting period; the
  prorated HSA limit shows the monthly allowance the proration is built from. Where a per-paycheck
  figure would be invented rather than known — your old job's pay frequency is never asked for —
  the screen says so instead of showing one.

## 0.7.1

Two fixes on the new **Job change** screen, both found by a QA pass over 0.7.0 before it was
installed. Nothing else changed.

- **It offered a Roth IRA contribution you may not be allowed to make.** The screen used the flat
  $7,500 statutory limit and never looked at your income, so at a MAGI the rest of the app had
  already phased out to $0 it still said *"Reachable — put in $1,500 per month"*, and **Apply
  wrote $7,500 into your Tax tab**. It now reads the same income-aware limit every other screen
  uses, says **"Backdoor only"** when your income is past the phase-out, names the backdoor route,
  and Apply writes nothing you are not entitled to. Ticking the backdoor box on the Tax tab
  restores the full limit here too, automatically.
  One honest caveat, stated on the screen itself: that limit depends on your income for the
  *blended* year, and until you press Apply the app only knows the year you are leaving. The row
  says so, and the caveat disappears once Apply has run.
- **"After-tax room §415(c)" showed the cap, not the room.** It read $72,000 — the total
  annual-additions limit — where it should have shown what is left of that limit once your new
  deferral and employer match are counted (~$60,875 in the case that found it). The figure is now
  the actual room, and the note names the cap it comes from.

## 0.7.0

- **New — Job change (Tax tab).** A mid-year move breaks the app's assumption of one salary and
  one election, and it breaks it unevenly: the $24,500 elective limit follows *you* across both
  jobs, so what you already deferred eats the new job's room, while the total-plan limit follows
  the *employer* and resets at an unrelated one — so after-tax and mega-backdoor room reopens
  even though elective room does not. Getting those two the wrong way round is the classic
  job-change mistake. Add the wait before you are eligible again and the useful question stops
  being "what should I elect" and becomes "can I still get there at all", so the screen answers
  with a verdict — reachable, tight, out of reach, or no paychecks left — and, when it is
  reachable, tells you what to change from what you elect today. It also surfaces two numbers
  nobody sends you: the employer match you forgo during the eligibility wait (most plans do not
  true it up, so it is gone rather than delayed), and the Social Security tax over-withheld when
  two employers each withhold to the wage base — refundable on your return. HSA months are
  judged on the first of each month, the way the rule actually works, and the last-month rule is
  flagged rather than applied, because it commits you to a 13-month testing period.
  Nothing on the Tax tab moves until you press **Apply**.
- **Your investment accounts, rebuilt.** Groups now sit side by side instead of stacking in one
  narrow column, so the width carries more of your list rather than a wider row. The balance box
  and group picker have left the resting row for an editor that opens in place — on the light
  theme, an empty "new balance" box was the brightest thing in the row. Balances you have not
  updated in a while carry a soft wash so they are findable at a glance, the as-of date is
  visible and editable (it was silently stamped "today" before), and an account with no balance
  at all now says so instead of quietly counting as zero.
- **Setup's account controls work without visiting Actuals first.** Save balance, Add account and
  CSV import were all dead on a fresh load — no message, no error, nothing — because the code
  that wires them only ran when you opened the Actuals tab. Anyone who went straight to Setup
  found a panel that looked complete and did nothing.
- **Rename an account, and correct its balance, from the same row.** The pencil offered Type,
  Liability and Credit limit only; there was no rename at all, and the only route to a balance
  was a link to a different pane — which was itself dead. The row now opens on the account's real
  name, balance and as-of date, prefilled.
- **Categories reads as a table.** Swatch, name, built-in tag and "counts toward" now line up in
  columns instead of shifting position on every row depending on how long the category's name
  was, and the dropdown finally has a heading that says what it does.
- **Budget strategies line up.** Name, Need, Want and Investment sit on one line as four matching
  fields. Investment is worked out for you (100 minus the other two), so it now looks like the
  read-only figure it is rather than an empty box you were meant to fill in.
- **The net-worth forecast uses the whole card.** It was drawing at just over half the available
  width, and the age label at the right-hand end was cut off mid-character.
- **Money reads like money in more places, and more rows line up.** Four figures that were
  written straight to the screen missed their thousands separators; one FIRE tile rendered
  larger than the four beside it; and four panels — the Invest next-dollar results, the
  projection table, and the Setup panes — were capped well short of the space they had.
- **`/mo` and `/yr` are legible again.** In the narrowest rows the cadence marker was crushed
  against the field border, and in a few places it looked like a button that did nothing. It is
  now its own segment inside the field, and only the one you can actually click looks clickable.

## 0.6.2

- **Money reads like money everywhere.** The tax-bracket boxes showed bare digits — `640600`
  instead of `640,600` — because they were the one kind of field that cannot display a
  separator. Every money box in the app now carries its commas. Every one was checked, not
  just the ones on screen.
- **Fields line up.** Labels beside a date box sat a few pixels off the ones beside a text box,
  because date fields were the only control still using the browser's own styling. Every field
  is now the same height, so rows read as rows.
- **Room to breathe.** The FIRE assumptions panel had no space at all between its edge and its
  text; the small "Match 50% of first 6%" boxes were tight enough to crowd two digits against
  the arrows. Both have proper room now, and one field that was clipping its own hint text is
  wide enough for it.
- **Easier to tap.** The dismiss crosses and the bucket collapse arrows were around 13-16 pixels
  square on a phone, below the accessibility minimum. The symbols look the same; the area
  around them that responds to a tap is bigger.
- **Sharing an expense inside a what-if.** Creating a shared line is deliberately not allowed
  inside a what-if — it would write real household data from a hypothetical. But the "Share…"
  links stayed on screen anyway, so the only way to find out was to click one and be told no.
  They are now hidden while a what-if is open, and come back when you leave.
- **Leaving a what-if actually leaves.** Choosing **Exit — keep** immediately asked "Resume this
  what-if?" with a Resume and a Discard button, so the only thing that cleared the screen was
  Discard — which throws the sandbox away. You already chose to keep it, so the app no longer
  asks again. Your what-if is still there: it is offered the next time you open the app, and
  the picker's "Parked" entry resumes it from any device.
- **Screen readers can name two more fields.** The current-age and retirement-age boxes on
  Overview sit inside a sentence, which reads fine on screen and said nothing out loud.

## 0.6.1

- **Deleting an account works again.** The ✕ next to an account did nothing at all —
  not even the confirmation prompt. When Accounts moved onto the Setup tab in 0.6.0
  the button came with it but its wiring did not, so the click reached nothing. Every
  other control on that row (edit, save, cancel, type, "Fix") kept working, which is
  why it looked like only delete was broken.
- **Updating an investment balance works again.** Typing a figure into an account's
  "new balance" box and pressing **update** silently did nothing — no saved balance,
  no error, no message. The button and the code meant to handle it were referring to
  each other by two different names. Balances again save a dated snapshot, so the
  net-worth trajectory and FIRE progress stay honest.

- **Balances saved in the evening are dated correctly.** A balance updated after about 7pm
  was stored with tomorrow's date and then displayed as "dated ahead", because the app
  wrote the date in UTC and read it back in your own timezone. The same slip affected a
  venture's start date and the 12-month CSV range. Every date the app calls "today" now
  means today where you are.

Both were silent failures: nothing appeared to go wrong, the thing you asked for
simply did not happen. Both now have tests that drive the real controls in a real
browser and check the server afterwards, so neither can come back unnoticed.

## 0.6.0

- **Every tab has a contents strip now.** It sits under the tab bar, tells you what
  is on the tab, and carries the number that matters — "Accounts 7 · $190,637 ·
  2 stale", "House $5,541/mo", "Car $813/mo" — so you can read the answer without
  opening the screen. On the bigger tabs it is a switcher: click a name and you go
  there instead of scrolling past everything else.
- **The big tools got their own screen.** Tax, Budget, Invest and Decisions were
  each one long scroll of everything at once. Now Invest is Accounts / Next dollar /
  Projection, Decisions is House / Car, and Tax splits its tables and comparisons
  out. One job per screen, the whole width for it.
- **The answer comes first.** House, Car and the next-dollar plan all used to put
  twelve or nineteen input fields above the conclusion you came back for. The
  verdict is now at the top and the inputs sit under it.
- **Settings moved out of the way.** Categories, spelling aliases, budget
  strategies, accounts and import/snapshots now live on their own **Setup** tab
  instead of hiding inside the tabs you use for daily work.
- **Fewer things hidden behind a click.** Sections that had no reason to be
  collapsed no longer are — the tax tables, the house loan assumptions, and the
  car's fine print are all just visible. The ones still worth collapsing now say
  what is inside them before you open them ("6.5% · 30 yr · 20% down", "2 values
  edited"), so you can decide whether to bother.
- **Your account balances now show their age.** A balance reads "2 weeks ago" or
  "4 months ago" instead of a raw date, and anything older than about a quarter is
  flagged. If any are stale, a line at the top of Accounts says so plainly, because
  your net worth and FIRE progress quote those figures with no hint of how old they
  are.
- **Ventures moved to Actuals, and tells you when it has gone quiet.** It lives
  next to the transactions that feed it now. A venture with no activity for three
  months is marked, and it stops projecting a payback date off dead data — it used
  to keep saying "a few months to breakeven" forever, slowly stretching, long after
  you had stopped tracking it.
- **Car: pick your own "keep it" years.** 3, 5 and 10 are still there; type any
  number from 1 to 40 and it works the comparison out properly for that year rather
  than guessing between the others. Years you add stick around.
- **Numbers stopped getting cut off.** Tax bracket amounts were rendering as
  "124(" in a box too narrow for them. Fixed, and the tables now line up in one
  column you can scan.
- **Wide screens are used properly.** Cards that stretched to fill a large window
  were leaving labels a thousand pixels from the boxes they belonged to, and long
  paragraphs running the full width of the screen. Text and form fields now hold a
  readable width; tables and charts still get all the room they need.

## 0.5.0

- **Share expenses with someone you live with.** A shared line is a real record you
  both see: you each keep your own budget, and your own share of the rent folds into
  it. Split it by percentage or by a flat amount, or pool contributions toward one
  total. Open **Share expenses with your partner** on the Budget tab, tick the
  categories, and share them in one go — grouped by bucket, with a select-all per
  category, rather than one line at a time.
- **Sharing something no longer moves it.** A subscription shared out of Basic
  Wants › Subscriptions used to reappear at the top of Needs, because placement was
  guessed from the bucket *type* and two buckets can share a type. Shared lines now
  keep the bucket and sub-group they came from, and you can drag them anywhere you
  want them — including into a sub-group.
- **You can un-share something.** There was no way to undo it. "Remove from shared"
  now hands the money back as your own budget line at the amount you had, instead of
  deleting it and quietly leaving a hole in your plan.
- **Split by income, set once.** Enter both incomes in one place and it suggests a
  proportional split you can save as a preset — instead of retyping incomes on every
  expense. Your own income comes from the Tax tab; your partner's is typed by you and
  is never read from their data.
- **The split adds up before you commit.** A split that does not total 100% now says
  so as you type, with how far off you are, instead of accepting the form and
  refusing at the button.
- **Your share of a promoted line is correct.** Turning a 65/35 line into a shared one
  recorded the *whole* bill as your contribution — $2,000 where $1,300 was true. That
  inflated your Needs bucket, your remaining balance and your 50/30/20 verdict, and
  the original figure could not be recovered afterwards.
- **A shared line can no longer be taken over.** Anyone on a shared line could rewrite
  its shares and zero out the other person, archive it, or restate the total — through
  a path the owner-only delete check never saw. The owner now controls the line; a
  participant can adjust what they contribute.
- **What-If no longer restores split percentages onto the wrong line.** Budget items
  were tracked by their position in a list, so adding, deleting or reordering anything
  could restore a saved split onto a different line — or drop it — without a word.
  Items now carry a permanent identity, and anything that cannot be matched is
  reported by name instead of swallowed.
- **First run says the numbers are an example.** The app ships with a worked example
  so you can see it compute, but nothing said so — you could act on a tax bill and a
  30-year forecast built from figures that were never yours. It now says so plainly,
  with one tap to clear them.
- **Budget feedback grades the month, not you.** The verdict now reads "Investing
  $1,420/mo — $340 above the 20% target" rather than judging your rate, and bad news
  carries a next step: how much a day gets you back on plan, or — when fixed bills
  already exceed the plan — that spending less day to day cannot fix it.
- **Nothing runs off the side of the screen.** The Budget tab pushed the page sideways
  on narrow and half-width windows, including inside Home Assistant's own sidebar
  layout. Wide content now scrolls inside its own panel.
- **Easier to see and to operate by keyboard.** Field borders, the "no spend" rows and
  several payment controls were too faint to make out; the tab bar told screen readers
  nothing about which tab was selected; delete and edit icons announced as "cross
  mark" with no idea which row. All fixed. The **$** beside an amount also stopped
  looking like a button — only the **/yr** chip is clickable, and now only it looks it.
- **Linked accounts warns you what it does.** It merges two sign-ins into one profile
  and hands over your whole workspace, which is not partner-sharing — and it was one
  click away from someone looking for exactly that.

## 0.4.0

- **Refunds now subtract instead of adding.** Marking a transaction as a refund
  showed the money coming back on the ledger row, but every category total still
  counted it as spending — so a category you'd been refunded could read wildly
  over budget. Golf, for example, showed $296.93 against a $200 budget (148%)
  when the truth was a net refund of $149.93. Category totals, the recurring
  matcher, and partner shares all handle refunds correctly now, and a category
  that ends the month net-negative renders properly instead of drawing a full bar.
- **Your accounts have real balances.** Each account now carries a running
  balance driven by the money you actually log, anchored to a balance you enter
  once. Credit cards gained a credit-limit field, and the app reconciles what it
  computed against what you tell it, to the cent.
- **Cards show how much of your limit you're using.** The "Pay off your cards"
  section now draws a utilization meter for any card with a limit set — calm
  under 30%, warning above 70% — and it updates the moment you save a limit.
- **A one-tap fix for miscategorised debts.** Cards and loans created before
  balances existed were recorded as assets, which made them count the wrong way
  in your net worth (an Amex reading −$2,588 rather than money owed). Any
  affected account now shows "Recorded as an asset — Fix"; tapping it corrects
  the stored record, not just the display.
- **The Manage panel is no longer a wall of live forms.** Categories and accounts
  share one aligned layout with their actions anchored to the right edge instead
  of landing somewhere different on every row. Accounts are readable rows you
  edit one at a time, rather than six always-on controls each. Deleting an
  account now warns you first — and says plainly that it also deletes that
  account's transactions and snapshots.
- **Accounts without a balance stop guessing.** Instead of showing a meaningless
  lifetime sum of everything ever logged, they invite you to set a starting
  balance.
- **The category, payee and tag suggestion lists are readable again.** The
  browser's built-in dropdown couldn't be styled — its highlighted row was
  effectively invisible in the light theme — so it's been replaced with our own,
  with full keyboard support and proper contrast in both themes.
- Polish: the payment Amount box no longer renders twice the width of the Date
  field next to it.
- Under the hood: refunds can no longer be applied to a split transaction
  through the edit path (creating one was already blocked), and the app's
  account-balance maths gained a full test matrix covering every combination of
  account type, debt flag and balance anchor.

## 0.3.9

- **"Am I on track?" now understands your sinking funds.** Spending drawn
  from a fund you saved up for (car repair, annual insurance) no longer
  reads as overspending — the monthly verdict excuses the funded part,
  attributed to the bucket where the money was actually spent, with a
  breakdown line showing what the funds covered.
- **What-If scenarios grew a details drawer.** Open it from the banner:
  rename the scenario, set its **activation month** explicitly (previously
  it silently assumed next month), and see the rest-of-year catch-up pace
  for your accounts and goals. The banner's delta readouts are now
  tappable chips that jump straight to the Tax, Budget, or FIRE tab.
- **Plan goals and funds inside a What-If.** Add "planned" goals and
  sinking funds while exploring a scenario — they're clearly badged, touch
  nothing real, and survive parking/resuming. Activating the scenario
  creates them for real; reverting it cleanly removes exactly what it
  created (anything you've since touched is archived instead of deleted,
  and pre-existing items with the same name are never affected).
- **What-If exits got tidier:** investment figures you typed while
  exploring no longer linger after a discard, and the two-device sync
  notice now explains itself in plain language.
- Polish: the Overview tile is now labeled "Tax-advantaged invest/yr" (it
  never included regular brokerage investing), the Budget catch-up notice
  and pop-up shadows follow your theme properly, and the partner-share
  hatching re-themes in light mode.
- Under the hood: the developer identity override is now structurally
  disabled in the production image (it was already inert behind Home
  Assistant's ingress — now it's impossible).

## 0.3.8

- **Linked accounts now truly share one view.** Fixed the reported bug where
  two linked logins saw the same transactions but *different* budget
  categories (one stuck on the starter template). Three causes, all fixed:
  a device now shows the shared profile immediately after linking (one
  reload, not two); a long-lived app view (like the phone companion app)
  now re-checks who you are whenever it returns to the foreground and pulls
  the shared profile on its own — no reload ritual; and entering What-If
  Mode during startup no longer silently skips the sync (it catches up when
  you exit).
- **Your shared profile can no longer be overwritten by a stale device.**
  If a device with an outdated identity tries to save, the server now
  refuses, the device re-syncs itself, and your real data stays intact —
  previously such a save could silently replace the shared profile with
  old values, with no warning.
- Safety hardening along the way: a failed identity check can never change
  who the app thinks you are mid-session; if a genuine identity change
  displaces unsaved edits, a backup snapshot is taken and a visible notice
  shown; and a background sync will never repaint a field you are actively
  typing in.

## 0.3.7

- **One MAGI, the correct one.** The Tax and Invest tabs now share a single
  MAGI figure computed once by the engine — no more two tabs showing
  different numbers for the same state. The figure now correctly excludes
  §125 insurance premiums and **includes your recurring investment income**
  (interest, dividends, capital gains), so a Roth-IRA "eligible" readout can
  no longer be fooled by wages alone. The ESPP/RSU sale *explorer* is
  deliberately excluded — exploring "what if I sell" moves your AGI estimate
  but never flips your real eligibility.
- **Over the Roth limit? The app warns — it never touches your number.**
  Previously, crossing the MAGI limit silently overwrote your entered Roth
  IRA contribution. Now the field keeps exactly what you typed and shows a
  clear warning ("cap $0 — reduce it or use the backdoor") instead.
- **The Next-Dollar plan follows your actual paycheck.** The waterfall's
  401(k) dollars now split between Traditional and Roth exactly per your
  Tax-tab election (e.g. 80/20) instead of routing everything to the
  strategy's own pick, and the IRA step honors your Roth-IRA/backdoor
  election. The Traditional-vs-Roth recommendation remains — as advice,
  shown next to your current election, never silently overriding it.
- **Your payroll election is visible on the Invest tab** — a line under the
  plan shows exactly what your Tax tab elects, so you can always compare
  the plan against reality.
- **No more silently-frozen projections.** If you ever hand-edited a
  projection row, auto-sync from the Tax tab stopped without telling you.
  Now a hint appears when the Tax tab has moved on, with a one-tap
  "Re-sync from Tax" to catch up.
- Fixed: the What-If banner's "Income base" delta could be wildly inflated
  by a stale cached figure — both banner deltas now derive from the same
  snapshot, so equal contributions mean equal deltas. Also fixed: planner
  contribution rooms stuck at 0 from an old session now self-heal to the
  annual limits when all four are zero.

## 0.3.6

- **Tell the app who you are, once.** The Overview forecast now carries an
  "About you" pair — your age and target retirement age (default 65) — and
  that one setting drives every horizon in the app: the Overview forecast,
  the Invest projections, and the retirement inputs. Charts now read
  "age 65" instead of "+30y", and the horizon adjusts itself.
- **The forecast uses your real numbers.** Current net worth is sourced
  from your Invest accounts and Annual invested from your full plan
  (Budget + Tax contributions) — locked by default with a clear muted
  style, unlockable for manual overrides, with a drift hint if your manual
  value wanders from the source.
- FIRE keeps its own "Target FI age" on purpose — when work becomes
  optional is a different question from when you plan to stop; a note ties
  the two together.
- Formatting audit: fixed a shadow artifact on locked fields, a focus ring
  that stayed blue under the gold theme, and a column misalignment.

## 0.3.5

- **AGI and MAGI in the Tax summary.** A new "Your MAGI" row shows AGI and
  MAGI (Roth IRA) side by side, with the distance to the Roth phase-out and
  a color cue only when you're near the cliff. When they differ, the AGI
  tile shows why ("MAGI + $X investment").
- **FIRE now counts all your saving.** The FIRE tab's annual-savings figure
  was missing your 401k/HSA/Roth payroll contributions — it now includes
  them, so your savings rate and FI window reflect your real plan.
- **The Invest tab pulls from your plan.** The Projection table's Taxable
  contribution can seed from your Budget's investment lines ("Use Budget
  plan"), and the Next-Dollar planner gains "Pull from Tax + Budget" —
  income, state, essential expenses, and your full planned savings fill in
  one tap (everything stays editable; contribution rooms are set to the
  full annual limits so the plan decides what fills them).
- **HENRY Playbook v2 strategy.** The Next-Dollar planner gains a waterfall
  strategy selector: the default order, or the community HENRY playbook
  (match → 6-month emergency fund → HSA → 401k/IRA incl. backdoor →
  mega-backdoor → debts ≥5% → taxable), with its allocation guidance and
  RSU/insurance notes — clearly attributed, not financial advice.

## 0.3.4

- **What-if picker with cross-device parking.** The What-If button now opens
  a picker: jump straight into any saved what-if by name (rename/delete
  inline), start a new one, or resume your **parked** what-if — "Exit — keep"
  now saves it to your account, so a what-if parked on one device can be
  resumed on another.
- **Pick your own category colors.** Every category — including the built-in
  Need/Want/Investment/Travel/Other — can be recolored in Manage Categories,
  and the color applies everywhere (bars, chips, filters, fund labels), with
  one-tap reset to the default.
- **"Counts toward" budget math.** Each category can be assigned to Need,
  Want, or Investment for the 50/30/20 comparison (or kept standalone). The
  framework rows fold assigned categories in ("incl. Car"), so the targets
  finally compare against everything — no more invisible spending.
- **Budget buckets: collapse & reorder.** Minimize any bucket and drag whole
  buckets into your preferred order — useful for keeping two same-kind
  buckets separate.
- **Yearly sinking funds.** Mark a fund (car insurance, annual credit-card
  fees) as renewing yearly: the target date rolls forward automatically and
  the fund lens shows the next renewal plus what you've saved/drawn this
  cycle.
- Fixed: the category autocomplete dropdown was near-unreadable in the light
  theme (it now follows the app's theme).

## 0.3.3

- **A cleaner transactions filter.** The wall of tag chips is gone — one
  compact "Filter" control opens a searchable picker, and the active filter
  (tag, card, or category) shows as a single removable chip. A month with
  no matches now explains the active filter instead of showing an empty
  table.
- **Forms look sharper.** Input fields stand out clearly from their cards in
  both themes (the light theme especially), with a theme-matched focus
  glow, and every input column now starts and ends on the same pixel —
  no more ragged edges from differing unit labels.
- Fixed: the link-code entry box was squeezed to a sliver by its button;
  stacked buttons in the settings panels were offset a few pixels from
  each other; a styling leak drew a double border around inputs.

## 0.3.2

- **Link your accounts.** If one person has multiple Home Assistant logins,
  link them into a single profile: Settings gear → Linked accounts →
  generate a code on the profile you're keeping, enter it from the other
  account within 10 minutes. Both logins then share the same data and
  rights; unlink any time. Codes are single-use and rate-limited; treat a
  live code like a house key — whoever enters it joins the profile that
  issued it.
- **Names instead of ids.** The household roster, transfer-ownership picker,
  and linked-accounts list now show each account's Home Assistant display
  name (with a short id suffix); the owner can rename entries in-app where
  no name is available.

## 0.3.1

- **Sinking funds.** Set aside money monthly for irregular expenses (car
  maintenance, travel): create funds in the Budget tab (with an optional
  target), reserve the monthly amount in your plan with one tap, and link
  real transactions as contributions or draws in Actuals — the fund lens
  shows each reserve building up and how much of a big expense was
  pre-funded.
- **Transfer ownership.** The household's owner seat (all shared data +
  admin actions) can now be handed to another member: Settings gear →
  Transfer ownership. Useful when the wrong account ended up as owner —
  the new owner gets everything instantly, nothing is copied or moved.
- **Consistent selected states.** Everything selected — tabs, chips,
  buttons — now shows white text on the deeper accent fill, in both themes
  (this also fixes a text-contrast failure in the light theme's chips).
- **No more automatic backup downloads.** The one-time profile migration
  now asks: download a backup file, continue without, or cancel — nothing
  downloads unless you choose it (the server still takes its own database
  backup regardless). Also fixed a race that could download the file twice.

## 0.3.0

- **Your plan now follows you across devices.** Tax inputs, budget setup, FIRE
  assumptions, and categories are stored in your personal server-side profile
  (per household member) instead of living only in one browser. The first time
  you open the app after this update, a one-time migration runs: it saves a
  backup file to your device and asks you to confirm before anything syncs.
  Keep that file until you're satisfied everything looks right.
- **Restore is now guarded.** Restoring a backup that would replace newer data
  warns you first, with a real Cancel; if a sync ever does replace newer data
  from another device, a visible notice appears and the previous version is
  kept one level back.
- Hardening under the hood: backup restores can no longer rewind profile
  version history (the cause of "old values coming back" during testing), and
  malformed backup files are rejected cleanly.
- Opt-out lever: add `?profiles=0` to the URL to run a session the old way
  (browser-local only).

## 0.2.2

- **Each household member now has their own data.** Transactions, accounts,
  budgets/plans, goals, ventures, and scenarios are scoped per user. All
  existing data belongs to the owner; other members start with a clean,
  empty dataset the first time they open the app after this update. (The
  one-time migration runs automatically at update; a safety backup of the
  database is taken first.)
- **The app is now usable on phones.** Cards, forms, and the budget builder
  fit narrow screens (no more content cut off at the right edge); wide
  tables scroll within their own cards; tap targets are finger-sized. Fixes
  apply across all widths below 900px, in both themes.
- The full-database backup (owner-only) is relabeled "household-full" — it
  contains every member's data.

## 0.2.1

- **The panel now opens to every household user, not just admins**
  (`panel_admin: false`). Anyone with a Home Assistant login can open
  **Finance** in the sidebar.
- To keep that safe, a minimal identity guard was added ahead of full
  per-user profiles: **Restore**, both backup downloads (full and Actuals
  only), and the transactions **CSV export** now require the household
  owner. Other members see those buttons hidden and get a friendly
  "owner only" message if they hit the API directly. Everything else —
  the planning tools, What-If Mode, Print, the theme picker — stays open
  to everyone.
- **Important:** the app does not yet have per-user data. Until per-user
  profiles ship, all household members share one dataset — a member's
  transactions land in the same actuals ledger as everyone else's, and
  plan/tax inputs remain per-device (stored in each browser, not per-user
  on the server). Treat this release as shared-household access, not
  multi-user separation. One known limitation of the same guard: because
  **Back up** bundles the owner-only full/Actuals backups with the
  client-only "Settings only" backup, members can't currently download
  their own settings-only backup file — their plan/tax inputs are still
  safe in their browser, they just can't export them until per-user
  profiles land.

## 0.2.0

- **New pill-style tab navigation.** The active tab now shows as an accent
  pill, making the current section clearer at a glance.
- **Consolidated header.** Brand, tabs, and actions now share a single row.
  A new **Settings** (gear) menu holds Print/PDF, Restore, Reset, and a
  Show/Hide-disclaimer toggle; **Back up** and **What-If Mode** stay
  top-level for quick access.
- Fixed the header split-button's hover/focus outline: the caret half was
  missing its left border, so the accent ring never closed around it. Both
  halves now keep full borders (the caret still overlaps seamlessly) and the
  hovered/focused half draws its ring on top.
- **Dismissible disclaimer banner** that remembers you've dismissed it,
  plus a permanent one-line disclosure in the footer so the notice is
  never fully gone.
- **Typography standardization** — a consistent type scale across the app
  for a cleaner, more readable layout.
- **Home Assistant theme support.** The add-on now adopts a bundled theme,
  defaulting to the "Shiro" full-light theme. A new theme picker in
  Settings lets you switch between Full light, Shiro accent, and Classic
  dark, and remembers your choice. Falls back to the classic dark palette
  if no theme is present.

## 0.1.3

- Backup controls moved to the header: **Back up** still downloads the full
  backup in one click; the new **▾** menu next to it holds the selective
  backups (Actuals only / Settings only) and the transactions CSV export.
  The copies in Actuals → Manage are gone — one home for everything.

## 0.1.2

- **One-file backup & restore.** The header's new **Back up** button exports
  everything (settings + actuals) in a single file; **Restore** accepts it —
  plus every older backup format (nothing is stranded). Restore applies the
  database first and only touches browser settings after it succeeds.
- Backup now includes previously-missed settings: FIRE assumptions, custom
  categories, projected accounts, and the max-out planner.
- Selective backups (Actuals only / Settings only) from Actuals → Manage.
- Transactions **CSV export** with a date range (analysis/tax-prep; not a
  backup — deliberately not restorable).

## 0.1.1

- Add-on icon and logo.
- Backup app tag renamed to `financial-planning-suite` (matches the repo rename).
  Backups exported with the old `income-tax-calculator` tag still restore — forever.
- Now distributed via the public add-on repository
  [RR-AMATOK/ha-addons](https://github.com/RR-AMATOK/ha-addons) for one-click
  install and updates.

## 0.1.0

- Initial release: full app behind HA ingress (no published ports, no host
  mounts), private `/data` SQLite, `backup: cold`, `/health` watchdog,
  MQTT service discovery prepared for P1 (unused in this version).
