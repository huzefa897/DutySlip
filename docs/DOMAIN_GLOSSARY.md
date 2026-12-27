# DutySlip domain glossary

The authoritative vocabulary: one name per concept on screen, in code, in the
API and in the database. Terms are final and the code follows them.

## Terms

| Term | Meaning | Do not use |
|---|---|---|
| Duty Slip | One hired journey: date, car, distance, time and charges | Trip, Entry |
| Invoice | A bill issued to one company, grouping duty slips | Duty Slip |
| Company | The client organisation responsible for payment | Customer, Client |
| Business | Your own firm, which issues the invoices | Own Company |
| Guest | The person travelling, saved under a company | Party, Passenger, Billed To |
| Car | A car used for hired transport | Vehicle |
| Standard Rate | A car's default pricing | Global Rate, Default Rate |
| Company Rate | One company's own price for a car; may override only some fields | Company Car Rate, Override |
| Effective Rate | The rate actually applied, after Company Rate over Standard Rate | Resolved Rate, Applicable Rate |
| Duty Type | Regular or Outstation | Trip Type, Entry Type |
| Extra KMs | Regular duty: distance beyond 80 km | Additional KMs |
| Extra Hrs | Regular duty: time beyond 8 hours | Additional Hours |
| Driver Bhatta | Driver allowance charged on a duty slip | Bhatta |
| Parking | Parking charge on a duty slip | Parking Fee |
| Amount | The charge for one duty slip | Row Total, Trip Total |
| Total | The sum of an invoice's amounts | Grand Total, Invoice Total |
| Invoice Number | Prefix from Settings plus a running serial, stored on the invoice (`number`) | Reference, Ref |
| Duty Slip Draft | An unfinished new duty slip, autosaved (`DutySlipDraft`); not a duty slip | Draft Duty Slip |
| Snapshot | Details a duty slip or invoice keeps from when it was created | |
| Audit Entry | One recorded action on one record | History, Event |
| Draft / Finalised | Invoice workflow status | |
| Unpaid / Paid | Invoice payment status, independent of workflow status | |
| Unassigned | A duty slip on no invoice; not a status of the invoice | Unallocated |

## Distinctions

- A duty slip is one journey; an invoice groups duty slips.
- A guest travels; a company pays. "Billed To" is a valid label only for the company.
- "trip" is fine in ordinary prose about a journey, never as the name of the record.
- Invoice workflow status is the field `status`; payment is `payment_status`.
- An invoice and its duty slips share one Duty Type, named `duty_type` on both.
- Intermediate values keep specific names (`base_rate`, `extra_kms_amount`).

## Naming

| Concept | Python class | Python | JavaScript | Vue |
|---|---|---|---|---|
| Duty Slip | `DutySlip` | `duty_slip` | `dutySlip` | `DutySlipList.vue` |
| Invoice | `Invoice` | `invoice` | `invoice` | `InvoiceDetail.vue` |
| Company | `Company` | `company` | `company` | |
| Guest | `Guest` | `guest`, `guest_name` | `guest`, `guestName` | |
| Car | `Car` | `car` | `car` | |
| Company Rate | `CompanyRate` | `company_rate` | `companyRate` | |
| Effective Rate | | `effective_rates` | `effectiveRates` | |
| Duty Type | | `duty_type` | `dutyType` | |
| Business | `BusinessSettings` | `business_settings` | `businessSettings` | |

- API paths use kebab-case plurals (`/duty-slips/`, `/guests/`); payload fields
  use the Python snake_case names, with no translation layer.
- Relationships: `invoice.duty_slips`, `company.guests`, `company.company_rates`.
- Names above describe naming only; they do not call for new classes or components.

## Allowed legacy names

- Django migrations, which are never edited.
- The backup code that reads version 1.0 files.
- "Settings" as a navigation label and configuration concept.
