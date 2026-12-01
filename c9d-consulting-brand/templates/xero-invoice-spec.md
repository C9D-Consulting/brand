# Xero invoice theme spec

**Status: PROPOSED.** An application of The Dossier to the client invoice, built as a Xero custom
.docx branding theme. Treat it as a starting point until reviewed in Xero's own preview.

Generator: `generators/c9d_xero_invoice_build.py`. Renders: `renders/xero-invoice/`. Build with
`make xero-invoice`.

## Why a custom .docx theme

Xero is the ledger of record and issues C9D Consulting invoices. Its standard branding themes
allow a logo and a few font and layout options, which cannot carry The Dossier. A custom .docx
theme can. Xero merges the theme with each invoice and sends the client a PDF, so the .docx is
an input to Xero, never something a client opens.

## Faces

Xero renders custom .docx themes itself and is reported to strip embedded fonts. The theme is
therefore set in faces every renderer carries:

| Brand face | Theme face | Used for |
| --- | --- | --- |
| Inter Tight | Arial | Body, headings, figures |
| JetBrains Mono | Courier New | Chrome, labels, invoice number, payment reference |

This is a recorded departure from the type stack, limited to this artifact. Colour, rules,
structure, the wordmark and the closing line are unchanged. If Xero is shown to honour the brand
faces, change `FACE` in the generator and rebuild.

## Layout

US Letter, 0.75in side margins, one page for a typical invoice. Document mode (v3.0) on a white
page: the `color.document` tokens, one face (Arial), sentence case throughout, bold kept for what an
accounts-payable reader acts on (client and sender names, the due date, the amount due), and mono
nowhere: Xero renders Courier New thin and grey, so the remittance numbers are Arial too. The layout
follows the "C9D Consulting Invoice" design canvas (2026-11-30). Top to bottom:

1. Masthead: the horizontal light wordmark (cropped to its ink and flattened onto white, because
   Xero rasterises images and mishandles transparency) and "Client confidential" in stamp; hairline.
2. Title: "Invoice" with the invoice number beside it in ink dim. The one place the number leads.
3. Parties: Billed to and From in two balanced columns. The From address is set in sentence case
   in the generator (`ORG_ADDRESS`), because Xero prints the organisation address in capitals.
4. Facts row under a hairline: Issued, Due (bold), and Engagement and reference, small labels over
   values. Xero's .docx themes expose no tracking categories, so the Engagement ID travels first in
   the Reference field, as handbook stage 13 sets: `ENG-2026-003 · Work Order #1 · PO 4481`.
5. Amount-due panel: bg-2 fill with a stamp-dim bar on the left; amount due large, then Pay by with
   the due date and the payment-reference instruction.
6. Line items with a quiet header, then the totals as rows of the same table (as in Xero's starter
   template), Amount due last under a heavy rule.
7. How to pay beside Terms, in one flat table: label and value columns with a hairline per row, and
   the Terms cell merged down the right. Terms: the client-neutral line, the billing contact and
   Xero's pay-online link when a payment service is set up.
8. Footer on every page: the closing line in italic above the rule, then the attribution. It sits in
   the footer so it can never push the body onto a second page.

Word merges tables that touch, so every table is separated from the next by a spacer paragraph of
exact small height. Remove one and two sections fuse into one table. Keep-with-next is set only
between rows of a table, never from a table's last row: Xero's renderer (Aspose) moves the whole
chain to the next page rather than break it.

## Merge fields

Every name below is taken from Xero's own starter template
(`DOCX-invoice-template-tax-inclusive-NZ.docx`, downloaded from Xero's advanced invoice template
guide). Names not in that template are not used, because a wrong name prints blank.

| Field | Where |
| --- | --- |
| `InvoiceNumber` | Masthead, facts, amount panel, remittance reference |
| `InvoiceDate`, `InvoiceDueDate` | Facts and amount panel, `\@ "MMM d, yyyy"` |
| `Reference` | Facts. Carries Engagement ID, work order or SOW, and any client PO |
| `ContactName`, `ContactPostalAddress` | Billed to |
| `OrganisationName`, `OrganisationPostalAddress` | From |
| `OrganisationTaxDisplayName`, `OrganisationTaxDisplayNumber` | From. Set in Xero under Organisation details, so the EIN never lives in the theme |
| `InvoiceCurrency` | Amount panel and Amount due labels |
| `TableStart:LineItem` ... `TableEnd:LineItem` | First and last cell of the one line-item row |
| `Description`, `Quantity`, `TaxInclusiveUnitAmount`, `TaxInclusiveLineAmount` | Line items |
| `InvoiceSubTotal`, `InvoiceTotal`, `InvoiceTotalNetPayments`, `InvoiceAmountDue` | Totals rows |
| `TableStart:TaxSubTotal`, `TaxCode`, `TaxTotal`, `TableEnd:TaxSubTotal` | Tax row, repeated by Xero once per tax rate |
| `PaymentMessageAndUrl` | End of Terms. Blank unless Xero online payments are set up |

Money uses Xero's switch, `\# "#,##0.00;(#,##0.00)"`, so credits show in parentheses; quantity uses
`\# "#,##0.00##"`.

The totals are rows of the line-item table, as in Xero's template. The tax row is a repeating
region, so it shares its row with nothing else; that is why the remittance details sit in their
own block below the totals rather than beside them.

The line amounts are the tax-inclusive pair because those are the names Xero's template confirms.
Every current C9D Consulting invoice is tax exempt, where inclusive and exclusive are equal. If a
client is ever invoiced with sales tax, check the line amounts in Xero's preview before sending.

Every field shows a sample value as its result, and the region markers show nothing, so the
unmerged template reads like a finished invoice in Word and in phone previewers. Xero reads only
the field codes. When editing in Word, a field shades grey when selected and Alt+F9 shows the codes;
never type over a field.

## Robustness rules

- Every table declares a percentage width. Simple previewers autofit tables with a fixed or auto
  width down to their content.
- `tblInd` equals the left cell padding on filled or ruled tables, so fills sit on the margins.
- Paragraph and table properties are written in ECMA-376 order; the file passes OOXML validation.
- The stock `docDefaults` spacing (10pt after, 1.15 lines) is zeroed, or every unformatted cell
  paragraph inflates its row.

## Before upload

Remittance details (bank, ACH and wire routing numbers, account) and the tax ID never live in this
repository. Build the copy for upload with a JSON file kept outside it:

`python3 generators/c9d_xero_invoice_build.py template out.docx /path/outside/repo/remittance.json`

(or set `C9D_INVOICE_PRIVATE`). Keys: `bank`, `routing_ach`, `routing_wire`, `account`,
`tax_id_label`, `tax_id`. Equal routing numbers print as one "Routing (ACH and wire)" row. Without
the file, the build prints bracketed placeholders and takes the tax ID from Xero's organisation
settings. No editing in Word either way: a change to the invoice is made here and rebuilt.

Then in Xero: Invoice settings, the branding theme, upload the built .docx, and preview a draft
invoice before setting the theme as default.
