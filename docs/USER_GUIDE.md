# DutySlip User Guide

This guide is for daily users who manage companies, cars, duty slips, invoices,
payments and backups. Words are used as defined in the
[domain glossary](DOMAIN_GLOSSARY.md).

## What DutySlip Does

- A **duty slip** records one hired journey: date, car, distance, time and charges.
- An **invoice** bills one company for a group of duty slips.
- A **company** pays; a **guest** is the person who travels.

## First-Time Setup

Open **Settings** in the sidebar, enter your business name, ABN, address, phone
and email, upload a logo if you want one on invoices, choose a currency and
click **Save Settings**.

Then add your companies and cars.

## Companies

1. Open **Companies** and click **+ New Company**.
2. Enter the company name and ABN, then click **Create Company**.

A company used by duty slips or invoices cannot be deleted.

### Company Rates

Each car has standard rates. A company can have its own rate for a car.

1. On the company, click **Car Rates**.
2. Choose a car and enter only the rates that differ: base, extra KM, extra hour
   or outstation per km.
3. Click **Save Override**.

A blank field uses the car's standard rate.

## Cars

Open **Cars**, click **+ New Car**, enter the name and standard rates, then click
**Create Car**.

### How a Duty Slip Is Priced

**Regular** duty:

- The base rate is always charged.
- Extra KMs are charged beyond 80 km.
- Extra hours are charged beyond 8 hours.

**Outstation** duty:

- Every KM is charged at the outstation rate. Time is not charged.

Driver bhatta and parking are added to both. The result is the duty slip's
**amount**. A duty slip keeps the rates it was priced at, unless you change its
car or company.

## Duty Slips

### Create a Duty Slip

1. Click **Create** in the sidebar, then **Duty Slip**.
2. Choose the company, guest, date, car and duty type.
3. Enter start and end KMs, and for regular duty the start and end times.
4. Add driver bhatta, parking and notes if needed.
5. Click **Save Duty Slip**.

Guest names already used for that company are suggested.

### Find, View and Change Duty Slips

Open **Duty Slips**. Search by guest name, or filter by company, car, duty type
and date. Click a row to see the duty slip, and use the row menu to edit or
delete it.

Changing a duty slip on an invoice updates that invoice's total.

### Print and Export

Tick one or more duty slips to show the action bar:

- **Print Slips** prints the duty slips themselves, two to a page.
- **Print Report** prints a list with a total.
- **Export Excel** downloads the same list as a spreadsheet.

## Invoices

### Create an Invoice

1. Click **Create** in the sidebar, then **Invoice**.
2. Choose the company, guest and duty type.
3. Click **Create Invoice**.

An invoice and its duty slips always have the same duty type.

### Add Duty Slips

On the invoice:

- Click **+ Add Duty Slip** to create one directly on this invoice.
- Or tick entries under **Unassigned Duty Slips** and click **Assign Selected**.
  Unassigned duty slips for the same company, guest and duty type are offered.

### View and Edit

The invoice is shown as it will print. Below it, open a duty slip to see it.
Click **Edit** to change only this invoice's duty slips, then **Done**.

### Status and Payment

An invoice is **Draft** or **Finalised**, and separately **Unpaid** or **Paid**.
Duty slips cannot be moved on or off a finalised invoice. Click **Mark Paid**
when payment arrives.

### Print and Export

Click **Export** on the invoice:

- **Print** prints what you see on screen.
- **Download PDF** produces the PDF layout.
- **Export Excel** downloads a spreadsheet.

To export or print several invoices, tick them on the **Invoices** page.

## Backups

Open **Settings**, then **Backup Settings**.

- Download a backup file regularly and keep it somewhere safe.
- **Restore** replaces all current data with the file. Download a fresh backup
  first.
- Backups made by earlier versions of DutySlip can still be restored. Backups
  made by this version cannot be restored by earlier versions.

### GitHub Backups (Optional)

Create a private GitHub repository and a personal access token with access to
it, enter your username, repository name and token, then click
**Save GitHub Settings**. The token is not shown again.

## Common Issues

**A total looks wrong.** Check the duty type, KMs, times, driver bhatta and
parking, then the company rate and the car's standard rate.

**A company or car cannot be deleted.** It is used by existing duty slips or
invoices.

**No duty slips are offered for an invoice.** Only unassigned duty slips with the
same company, guest and duty type are listed.
