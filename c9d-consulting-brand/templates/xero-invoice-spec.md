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

US Letter, 0.9in side margins, one page for a typical invoice. Document mode (v3.0): the
`color.document` tokens from `assets/tokens.json` on a white page, sentence-case labels in the sans
face at bold weight, mono for identifiers only (invoice number, reference), no letterspaced capitals.
Top to bottom:

1. Masthead line: the horizontal light wordmark (cropped to its ink and flattened onto white, because
   Xero rasterises images and mishandles transparency) on the left; the invoice number in mono and
   "Client confidential" in stamp on the right; hairline below.
2. Title: "Invoice", bold, ink bright.
3. Parties: Billed to, From (with the tax ID line from Xero), and the invoice facts (number, issued, due, reference).
4. Amount-due panel: the summary panel of document mode, bg-2 fill with a stamp-dim bar on the left,
   amount due in display size, due date and the payment-reference instruction. An accounts-payable
   reader sees what to pay and by when first.
5. Line items: quiet header (sentence case, ink mute, rule-bright underline); description in bold ink
   bright with any second line of the Xero description in ink mute; quantity, rate and amount
   right-aligned.
6. Totals: rows of the line-item table, right side, Amount due last under a heavy rule. Then the
   remittance details (static, filled once in Word before upload) in their own block.
7. Terms: payment reference instruction, then a client-neutral line: invoiced under the agreement
   and the work order or statement of work named in the reference line, whose payment terms govern.
   The theme names no agreement type and restates no payment term, so one theme serves clients on a
   C9D Consulting CSA and SOW and clients on their own agreement.
8. Closing line in italic sentence case, then the attribution footer on every page.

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

Fill the bracketed placeholders (bank, routing numbers, account) in Word. They are deliberately
not in the generator, so no account details live in this repository. The billing contact in Terms
is billing@c9d.consulting, set as `BILLING_EMAIL` in the generator. Set the EIN in
Xero (Settings, Organisation details, tax display name and number), not in the theme. Then in
Xero: Settings, Invoice settings, New Branding Theme, Custom .docx, upload, and preview a draft
invoice before setting the theme as default.
