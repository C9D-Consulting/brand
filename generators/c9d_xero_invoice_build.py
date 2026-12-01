#!/usr/bin/env python3
"""c9d_xero_invoice_build.py: the C9D Consulting invoice, built as a Xero custom .docx
branding theme (The Dossier, document mode v3.0). Spec: c9d-consulting-brand/templates/xero-invoice-spec.md.

Usage:
  python3 generators/c9d_xero_invoice_build.py template out.docx   # Xero merge fields, for upload
  python3 generators/c9d_xero_invoice_build.py sample   out.docx   # sample values only, for review

In the template, every merge field shows a sample value as its field result, so the unmerged
file reads like a finished invoice in Word and in previewers; Xero reads only the field codes.

Tokens, attribution and closing line come from the brand repo (tokens.json) through
c9d_docx_build.load_tokens, so nothing about the palette is compiled in here.

Xero renders custom .docx themes itself and strips embedded fonts, so this theme is set
in faces every renderer has: Arial stands in for Inter Tight and Courier New for
JetBrains Mono. Change FACE below if Xero is confirmed to honour the brand faces.
"""
import os, sys, copy
HERE = os.path.dirname(os.path.abspath(__file__))
BRAND_REPO = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

import c9d_docx_build as b
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

TOKENS = os.path.join(BRAND_REPO, "c9d-consulting-brand", "assets", "tokens.json")
b.load_tokens(TOKENS)
C, BRAND = b.C, b.BRAND


def use_document_palette():
    """Document mode (v3.0): the invoice is read at length on paper and screen, so it takes
    color.document from tokens.json, not the older light map the Word build uses."""
    import json
    c = json.load(open(TOKENS, encoding="utf8"))["color"]["document"]
    v = lambda grp, k: c[grp][k]["value"].lstrip("#").lower()
    C.update(ink_bright=v("ink", "ink-bright"), ink=v("ink", "ink"), ink_mute=v("ink", "ink-mute"),
             ink_dim=v("ink", "ink-dim"), stamp=v("signal", "stamp"), stamp_dim=v("signal", "stamp-dim"),
             rule=v("rule", "rule"), rule_bright=v("rule", "rule-bright"),
             bg2=v("ground", "bg-2"), bg3=v("ground", "bg-3"), classified=v("crit", "classified"))


use_document_palette()

FACE = dict(sans="Arial", mono="Courier New")
LOGO_SRC = os.path.join(BRAND_REPO, "c9d-consulting-brand", "assets", "logos",
                        "c9d-consulting-wordmark-horizontal-light-transparent.png")
import tempfile
LOGO = os.path.join(tempfile.gettempdir(), "c9d-wordmark-light-cropped.png")


def prepare_logo():
    """Crop the brand PNG to its ink and flatten onto white: Xero rasterises images and
    handles transparency poorly, and the padding would inset the wordmark from the margin."""
    from PIL import Image
    im = Image.open(LOGO_SRC)
    c = im.crop(im.getbbox())
    bg = Image.new("RGB", c.size, (255, 255, 255)); bg.paste(c, mask=c.split()[3])
    bg.save(LOGO)
SIDE = 0.75
# Billing contact printed in Terms; the practice billing address, not a personal mailbox
BILLING_EMAIL = "billing@c9d.consulting"
# The firm's address, set in sentence case (Xero prints the organisation address in capitals)
ORG_ADDRESS = ["6780 Lakefair Circle", "Dallas, TX 75214"]
# Remittance details and tax ID: never in this repository. A build for upload reads them from a
# JSON file outside it (third argument, or C9D_INVOICE_PRIVATE). Without one, bracketed
# placeholders and Xero's tax fields are used. Keys: bank, routing_ach, routing_wire, account,
# tax_id_label, tax_id.
PRIVATE = {}
CONTENT = 8.5 - 2 * SIDE   # 7.0in text block
PAD = 144                  # 0.1in cell side padding, as the brand build

# ---- sample data for the review render ----------------------------------------------
SAMPLE = {
    "InvoiceNumber": "INV-0001",
    "InvoiceDate": "Nov 2, 2026",
    "InvoiceDueDate": "Nov 17, 2026",
    "Reference": "ENG-2026-001 · Work Order #1 · PO 44817",
    "ContactName": "Northwind Holdings, Inc.",
    "ContactPostalAddress": "Attn: Accounts Payable\n500 Main Street, Suite 1200\nDallas, TX 75201",
    "OrganisationName": "C9D Consulting LLC",
    "OrganisationPostalAddress": "Dallas, TX",
    "OrganisationTaxDisplayName": "EIN",
    "OrganisationTaxDisplayNumber": "00-0000000",
    "InvoiceCurrency": "USD",
    "InvoiceSubTotal": "38,850.00",
    "TaxCode": "Tax Exempt",
    "TaxTotal": "0.00",
    "InvoiceTotal": "38,850.00",
    "InvoiceTotalNetPayments": "0.00",
    "InvoiceAmountDue": "38,850.00",
    "PaymentMessageAndUrl": "",
    # results shown for the single line-item row in the unmerged template
    "Description": "Retainer delivery team, November 2026",
    "Quantity": "1.00",
    "TaxInclusiveUnitAmount": "38,850.00",
    "TaxInclusiveLineAmount": "38,850.00",
}
SAMPLE_LINES = [
    ("Advisory services under Work Order 1 to the agreement dated November 2, 2026. Period covered: "
     "November 1 to November 30, 2026. Hours performed: 60.0. Weekly working sessions with the "
     "leadership team on AI governance, platform selection and the delivery roadmap, with written "
     "recommendations after each session.", "60.00", "500.00", "30,000.00"),
    ("Platform readiness review, Work Order 1, deliverable 2.", "1.00", "8,850.00", "8,850.00"),
]

DATE = r'\@ "MMM d, yyyy"'
# Field names and switches follow Xero's own starter template
# (DOCX-invoice-template-tax-inclusive-NZ.docx), the reference for every name used here.
MONEY = r'\# "#,##0.00;(#,##0.00)"'
QTY = r'\# "#,##0.00##"'


class Inv:
    def __init__(self, mode):
        self.mode = mode
        self.doc = Document()
        self._setup()

    # ---- primitives ------------------------------------------------------------------
    def _setup(self):
        d = self.doc
        s = d.sections[0]
        s.page_width, s.page_height = Inches(8.5), Inches(11)
        s.left_margin = s.right_margin = Inches(SIDE)
        s.top_margin, s.bottom_margin = Inches(0.55), Inches(0.8)
        s.header_distance, s.footer_distance = Inches(0.35), Inches(0.35)
        st = d.styles["Normal"]
        st.font.name = FACE["sans"]; st.font.size = Pt(9.5)
        st.paragraph_format.space_before = Pt(0)
        st.paragraph_format.space_after = Pt(0)
        st.paragraph_format.line_spacing = 1.0
        # docDefaults in the stock template carry 10pt after and 1.15 lines; zero them
        dd = d.styles.element.find(qn("w:docDefaults"))
        if dd is not None:
            for sp in dd.iter(qn("w:spacing")):
                sp.set(qn("w:after"), "0"); sp.set(qn("w:line"), "240"); sp.set(qn("w:lineRule"), "auto")
        rpr = st.element.get_or_add_rPr()
        rf = rpr.find(qn("w:rFonts"))
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rf.set(qn(a), FACE["sans"])
        # no stray first paragraph
        body = d.element.body
        for p in list(body.findall(qn("w:p"))):
            body.remove(p)

    def run(self, p, text, size=9.5, color=None, mono=False, bold=False, caps=False, spacing=None):
        r = p.add_run(text)
        b.set_run_font(r, FACE["mono"] if mono else FACE["sans"], size, color or C["ink"],
                       bold=bold, caps=caps, spacing=spacing)
        return r

    def field(self, p, name, switch="", size=9.5, color=None, mono=False, bold=False):
        """A Xero merge field («Name») in template mode, the sample value in sample mode."""
        if self.mode == "sample":
            val = SAMPLE.get(name, name)
            lines = val.split("\n")
            for i, ln in enumerate(lines):
                r = self.run(p, ln, size, color, mono, bold)
                if i < len(lines) - 1:
                    r.add_break()
            return
        # The field result is what Word, previewers and PDF exports show until Xero merges.
        # Showing realistic sample values (not «FieldName») keeps the unmerged template
        # readable and laid out exactly like the invoice; Xero only reads the field code.
        self._merge(p, f"MERGEFIELD {name} {switch} \\* MERGEFORMAT".replace("  ", " "),
                    SAMPLE.get(name, name), size, color, mono, bold)

    def _merge(self, p, instr, result, size, color=None, mono=False, bold=False):
        r = self.run(p, "x", size, color, mono, bold)
        b.add_field(r, instr)
        # the add_field result run carries "1"; replace it with the result text (multi-line ok)
        res = None
        for t in p._p.iter(qn("w:t")):
            if t.text == "1":
                res = t; break
        run_el = res.getparent()
        lines = result.split("\n") if result else [""]
        res.text = lines[0]
        res.set(qn("xml:space"), "preserve")
        for ln in lines[1:]:
            br = OxmlElement("w:br"); run_el.append(br)
            t = OxmlElement("w:t"); t.set(qn("xml:space"), "preserve"); t.text = ln; run_el.append(t)
        if not result:
            run_el.remove(res)

    def raw_field(self, p, name, size=9.5):
        """TableStart / TableEnd markers: empty result, so they never show in Word or a preview."""
        if self.mode == "sample":
            return
        self._merge(p, f"MERGEFIELD {name} \\* MERGEFORMAT", "", size, C["ink_dim"])

    def para(self, container=None, before=0, after=0, line=1.25, align=None, keep_next=False):
        p = (container or self.doc).add_paragraph()
        b.para_format(p, before=before, after=after, line=line, keep_next=keep_next, align=align)
        return p

    def table(self, rows, widths, container=None):
        t = (container or self.doc).add_table(rows=rows, cols=len(widths))
        t.alignment = WD_TABLE_ALIGNMENT.LEFT
        b.table_no_borders(t)
        b.table_fixed(t, [Inches(w) for w in widths])
        tw = t._tbl.tblPr.find(qn("w:tblW"))
        # percentage width: simple previewers (iOS Quick Look) autofit dxa tables to their
        # content; a 100% table holds the full text block there and in Word
        tw.set(qn("w:type"), "pct"); tw.set(qn("w:w"), str(int(round(sum(widths) / CONTENT * 5000))))
        return t

    @staticmethod
    def align_fill(t, pad=PAD):
        """Default cell margins plus tblInd equal to the left padding, so a filled or
        ruled table sits exactly on the text margins in Word and LibreOffice."""
        tblPr = t._tbl.tblPr
        ind = OxmlElement("w:tblInd"); ind.set(qn("w:w"), str(pad)); ind.set(qn("w:type"), "dxa")
        tblPr.append(ind)
        tcm = OxmlElement("w:tblCellMar")
        for side, v in (("top", 0), ("left", pad), ("bottom", 0), ("right", pad)):
            e = OxmlElement("w:" + side); e.set(qn("w:w"), str(v)); e.set(qn("w:type"), "dxa"); tcm.append(e)
        tblPr.append(tcm)

    @staticmethod
    def cell_pad(cell, top=90, bottom=60, left=PAD, right=PAD):
        b.cell_margins(cell, top=top, bottom=bottom, left=left, right=right)

    @staticmethod
    def first_para(cell):
        return cell.paragraphs[0]

    def label(self, p, text, color=None, size=8.5):
        """v3.0: labels are sentence case in the sans face, weight standing in for Inter Tight 600.
        No letterspaced mono capitals."""
        self.run(p, text, size, color or C["ink_mute"], bold=True)

    @staticmethod
    def cell_left_bar(cell, color, sz=32):
        """Left accent bar, the summary panel's mark (stamp-dim is for non-text marks only)."""
        e = cell._tc.tcPr.find(qn("w:tcBorders")).find(qn("w:left"))
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), str(sz)); e.set(qn("w:color"), color); e.set(qn("w:space"), "0")

    # ---- sections (layout: the C9D Consulting Invoice design canvas, 2026-11-30) ------------
    # Hierarchy: title, then the amount-due panel, then the due date, then the parties. Bold is kept
    # for what an accounts-payable reader acts on: client and sender names, due date, amount due.
    # One face (Arial). Mono only where people copy character by character: remittance details.

    def spacer(self, pt=1):
        """A paragraph of exact small height. Word merges tables that touch, so every table is
        separated from the next by one of these."""
        p = self.para(after=0, line=1.0)
        p.paragraph_format.line_spacing = Pt(pt)
        p.paragraph_format.space_before = Pt(0)
        return p

    def small(self, p, text, color=None, size=9):
        """A quiet label: sentence case, regular weight, ink dim."""
        return self.run(p, text, size, color or C["ink_dim"])

    def chrome(self):
        """Masthead: the wordmark, and the classification on the right; a hairline below."""
        t = self.table(1, [CONTENT / 2, CONTENT / 2])
        b.table_zero_margins(t)
        c0, c1 = t.rows[0].cells
        for c in (c0, c1):
            b.cell_borders(c, bottom=(C["rule"], 4))
            b.cell_margins(c, top=0, bottom=150, left=0, right=0)
            b.cell_valign(c, "bottom")
        p = self.first_para(c0); b.para_format(p, line=1.0)
        p.add_run().add_picture(LOGO, width=Inches(1.62))
        for inl in p._p.iter(qn("wp:inline")):
            for a in ("distT", "distB", "distL", "distR"):
                inl.set(a, "0")
        p = self.first_para(c1); b.para_format(p, line=1.0, align=WD_ALIGN_PARAGRAPH.RIGHT)
        self.run(p, "Client confidential", 9, C["stamp"], bold=True)

    def masthead(self):
        """Title and invoice number together: the one place the number leads."""
        p = self.para(before=12, after=0, line=1.0, keep_next=True)
        self.run(p, "Invoice", 26, C["ink_bright"], bold=True, spacing=-0.02)
        self.run(p, "   ", 26)
        self.field(p, "InvoiceNumber", size=16.5, color=C["ink_dim"])

    def parties(self):
        """Billed to and From, two balanced columns."""
        t = self.table(1, [CONTENT / 2, CONTENT / 2])
        b.table_zero_margins(t)
        c0, c1 = t.rows[0].cells
        for i, c in enumerate((c0, c1)):
            b.cell_margins(c, top=260, bottom=0, left=0 if i == 0 else 230, right=230 if i == 0 else 0)
            b.cell_valign(c, "top")
        p = self.first_para(c0); b.para_format(p, after=4, line=1.0); self.small(p, "Billed to")
        p = c0.add_paragraph(); b.para_format(p, after=2, line=1.15)
        self.field(p, "ContactName", size=10.5, color=C["ink_bright"], bold=True)
        p = c0.add_paragraph(); b.para_format(p, line=1.4)
        self.field(p, "ContactPostalAddress", size=9.75, color=C["ink_mute"])
        p = self.first_para(c1); b.para_format(p, after=4, line=1.0); self.small(p, "From")
        p = c1.add_paragraph(); b.para_format(p, after=2, line=1.15)
        self.field(p, "OrganisationName", size=10.5, color=C["ink_bright"], bold=True)
        # The address is set here in sentence case: Xero prints the organisation address in capitals.
        for ln in ORG_ADDRESS:
            p = c1.add_paragraph(); b.para_format(p, line=1.4)
            self.run(p, ln, 9.75, C["ink_mute"])
        p = c1.add_paragraph(); b.para_format(p, line=1.4)
        if PRIVATE.get("tax_id"):
            self.run(p, PRIVATE.get("tax_id_label", "EIN") + " " + PRIVATE["tax_id"], 9.75, C["ink_mute"])
        else:
            # Xero fills these from Settings, Organisation details, so no identifier lives here.
            self.field(p, "OrganisationTaxDisplayName", size=9.75, color=C["ink_mute"])
            self.run(p, " ", 9.75, C["ink_mute"])
            self.field(p, "OrganisationTaxDisplayNumber", size=9.75, color=C["ink_mute"])

    def facts(self):
        """One row of facts under a hairline: Issued, Due (bold), and Engagement and reference.
        Xero's .docx themes expose no tracking categories, so the Engagement ID travels in the
        Reference field, first, as handbook stage 13 sets: "ENG-2026-003 · Work Order #1 · PO 4481"."""
        self.spacer(10)
        t = self.table(1, [1.55, 1.55, CONTENT - 3.1])
        b.table_zero_margins(t)
        rows = [("Issued", "InvoiceDate", DATE, False),
                ("Due", "InvoiceDueDate", DATE, True),
                ("Engagement and reference", "Reference", "", False)]
        for c, (lab, name, sw, strong) in zip(t.rows[0].cells, rows):
            b.cell_borders(c, top=(C["rule"], 4))
            b.cell_margins(c, top=150, bottom=0, left=0, right=160)
            b.cell_valign(c, "top")
            p = self.first_para(c); b.para_format(p, after=3, line=1.0); self.small(p, lab)
            p = c.add_paragraph(); b.para_format(p, line=1.2)
            self.field(p, name, sw, size=10.5, color=C["ink_bright"] if strong else C["ink"], bold=strong)
        self.spacer(12)

    def amount_band(self):
        """The summary panel: what to pay and by when, first."""
        t = self.table(1, [CONTENT / 2, CONTENT / 2])
        self.align_fill(t, 200)
        c0, c1 = t.rows[0].cells
        for c in (c0, c1):
            b.cell_shade(c, C["bg2"])
            b.cell_borders(c)
        self.cell_left_bar(c0, C["stamp_dim"])
        for c, side in ((c0, "right"), (c1, "left")):
            e = c._tc.tcPr.find(qn("w:tcBorders")).find(qn("w:" + side))
            e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), C["bg2"]); e.set(qn("w:space"), "0")
        self.cell_pad(c0, top=180, bottom=180, left=280, right=PAD)
        self.cell_pad(c1, top=180, bottom=180, left=PAD, right=280)
        b.cell_valign(c0, "center"); b.cell_valign(c1, "center")
        p = self.first_para(c0); b.para_format(p, after=5, line=1.0)
        self.run(p, "Amount due (", 9, C["stamp"], bold=True)
        self.field(p, "InvoiceCurrency", size=9, color=C["stamp"], bold=True)
        self.run(p, ")", 9, C["stamp"], bold=True)
        p = c0.add_paragraph(); b.para_format(p, line=1.0)
        self.run(p, "$", 24, C["ink_bright"], bold=True, spacing=-0.02)
        self.field(p, "InvoiceAmountDue", MONEY, size=24, color=C["ink_bright"], bold=True)
        p = self.first_para(c1); b.para_format(p, after=3, line=1.0, align=WD_ALIGN_PARAGRAPH.RIGHT)
        self.small(p, "Pay by", C["ink_mute"])
        p = c1.add_paragraph(); b.para_format(p, after=3, line=1.0, align=WD_ALIGN_PARAGRAPH.RIGHT)
        self.field(p, "InvoiceDueDate", DATE, size=13.5, color=C["ink_bright"], bold=True)
        p = c1.add_paragraph(); b.para_format(p, line=1.0, align=WD_ALIGN_PARAGRAPH.RIGHT)
        self.run(p, "ACH preferred. Quote ", 9, C["ink_mute"])
        self.field(p, "InvoiceNumber", size=9, color=C["ink_mute"])
        self.run(p, ".", 9, C["ink_mute"])
        b.row_no_split(t.rows[0])

    def line_items(self):
        p = self.para(after=0, line=1.0)
        p.paragraph_format.space_before = Pt(8)
        widths = [CONTENT - 0.6 - 0.9 - 0.9, 0.6, 0.9, 0.9]
        n = 1 if self.mode == "template" else len(SAMPLE_LINES)
        t = self.table(1 + n, widths)
        b.table_zero_margins(t)
        heads = ["Description", "Qty", "Rate", "Amount"]
        for i, h in enumerate(heads):
            c = t.rows[0].cells[i]
            b.cell_borders(c, bottom=(C["rule_bright"], 8))
            b.cell_margins(c, top=0, bottom=110, left=0 if i == 0 else 160, right=160 if i == 0 else 0)
            b.cell_valign(c, "bottom")
            p = self.first_para(c)
            b.para_format(p, line=1.0, align=None if i == 0 else WD_ALIGN_PARAGRAPH.RIGHT)
            self.run(p, h, 9, C["ink_mute"], bold=True)
        b.row_no_split(t.rows[0], header=True)
        rows = SAMPLE_LINES if self.mode == "sample" else [None]
        for ri, data in enumerate(rows, start=1):
            for i, c in enumerate(t.rows[ri].cells):
                b.cell_borders(c, bottom=(C["rule"], 4))
                b.cell_margins(c, top=90, bottom=90, left=0 if i == 0 else 160, right=160 if i == 0 else 0)
                b.cell_valign(c, "top")
                p = self.first_para(c)
                b.para_format(p, line=1.35, align=None if i == 0 else WD_ALIGN_PARAGRAPH.RIGHT)
                color = C["ink_bright"] if i == 3 else C["ink"]
                if data is not None:
                    self.run(p, data[i], 9.75, color)
                elif i == 0:
                    self.raw_field(p, "TableStart:LineItem", 9.75)
                    self.field(p, "Description", size=9.75, color=color)
                elif i == 1:
                    self.field(p, "Quantity", QTY, size=9.75, color=color)
                elif i == 2:
                    self.field(p, "TaxInclusiveUnitAmount", MONEY, size=9.75, color=color)
                else:
                    self.field(p, "TaxInclusiveLineAmount", MONEY, size=9.75, color=color)
                    self.raw_field(p, "TableEnd:LineItem", 9.75)
            b.row_no_split(t.rows[ri])
        self.totals_rows(t)

    def totals_rows(self, t):
        """Totals as rows of the line-item table, as in Xero's starter template. The tax row is a
        TaxSubTotal region that Xero repeats once per tax rate, so it shares its row with nothing."""
        rows = [("Subtotal", "InvoiceSubTotal", "plain"),
                (None, "TaxTotal", "tax"),
                ("Total", "InvoiceTotal", "total"),
                ("Less payments", "InvoiceTotalNetPayments", "plain"),
                ("Amount due", "InvoiceAmountDue", "due")]
        for lab, name, kind in rows:
            r = t.add_row()
            c = r.cells
            c[1].merge(c[2])
            strong = kind == "due"
            for ci in (0, 1, 3):
                cell = r.cells[ci]
                b.cell_borders(cell)
                b.cell_margins(cell, top=120 if strong else 55, bottom=30 if strong else 55,
                               left=0 if ci == 0 else 160, right=0)
                b.cell_valign(cell, "bottom")
            for ci in (1, 3):
                if kind == "total":
                    b.cell_borders(r.cells[ci], top=(C["rule"], 4))
                elif strong:
                    b.cell_borders(r.cells[ci], top=(C["ink_bright"], 12))
            p = self.first_para(r.cells[1]); b.para_format(p, line=1.0, align=WD_ALIGN_PARAGRAPH.RIGHT)
            if kind == "tax":
                self.raw_field(p, "TableStart:TaxSubTotal", 9.75)
                self.field(p, "TaxCode", size=9.75, color=C["ink_mute"])
            elif strong:
                self.run(p, "Amount due (", 9.75, C["ink_bright"], bold=True)
                self.field(p, "InvoiceCurrency", size=9.75, color=C["ink_bright"], bold=True)
                self.run(p, ")", 9.75, C["ink_bright"], bold=True)
            else:
                self.run(p, lab, 9.75, C["ink_mute"])
            p = self.first_para(r.cells[3]); b.para_format(p, line=1.0, align=WD_ALIGN_PARAGRAPH.RIGHT)
            self.field(p, name, MONEY, size=12.75 if strong else 9.75,
                       color=C["ink_bright"] if strong else C["ink"], bold=strong)
            if kind == "tax":
                self.raw_field(p, "TableEnd:TaxSubTotal", 9.75)
            b.row_no_split(r)

    def remittance_rows(self):
        bank = PRIVATE.get("bank", "[Bank name]")
        ach = PRIVATE.get("routing_ach", "[ACH routing number]")
        wire = PRIVATE.get("routing_wire", "[Wire routing number]")
        acct = PRIVATE.get("account", "[Account number]")
        rows = [("Beneficiary", "C9D Consulting LLC", False), ("Bank", bank, False)]
        if ach == wire:
            rows.append(("Routing (ACH and wire)", ach, True))
        else:
            rows += [("Routing (ACH)", ach, True), ("Routing (wire)", wire, True)]
        rows += [("Account", acct, True), ("Reference", "InvoiceNumber", True)]
        return rows

    def totals(self):
        """How to pay beside the terms: one flat table (no nesting), label and value columns on the
        left with a hairline per row, a gutter, and the Terms cell merged down the right."""
        self.spacer(1)
        rows = self.remittance_rows()
        n = len(rows) + 1
        t = self.table(n, [1.45, 1.85, 0.35, CONTENT - 3.65])
        b.table_zero_margins(t)
        for r in t.rows:
            for c in r.cells:
                b.cell_borders(c)
                b.cell_valign(c, "top")
        head = t.rows[0].cells
        head[0].merge(head[1])
        for ci in (0, 3):
            b.cell_margins(t.rows[0].cells[ci], top=420, bottom=60, left=0, right=0)
        p = self.first_para(t.rows[0].cells[0]); b.para_format(p, line=1.0)
        self.run(p, "How to pay: ACH or wire", 9, C["stamp"], bold=True)
        p = self.first_para(t.rows[0].cells[3]); b.para_format(p, line=1.0)
        self.run(p, "Terms", 9, C["ink_mute"], bold=True)
        for i, (k, v, mono) in enumerate(rows, start=1):
            c0, c1 = t.rows[i].cells[0], t.rows[i].cells[1]
            for c in (c0, c1):
                b.cell_margins(c, top=55, bottom=55, left=0, right=0)
                b.cell_valign(c, "center" if i < len(rows) else "top")
                if i < len(rows):
                    b.cell_borders(c, bottom=(C["rule"], 4))
            p = self.first_para(c0); b.para_format(p, line=1.0)
            self.run(p, k, 9, C["ink_mute"])
            p = self.first_para(c1); b.para_format(p, line=1.0)
            if v == "InvoiceNumber":
                self.field(p, v, size=9.5, color=C["ink_bright"], bold=True)
            else:
                ph = v.startswith("[")
                # Arial, not Courier New: Xero renders Courier New thin and grey
                self.run(p, v, 9.5 if mono else 9, C["stamp"] if ph else C["ink_bright"])
            b.row_no_split(t.rows[i])
        tc = t.cell(1, 3).merge(t.cell(n - 1, 3))
        b.cell_margins(tc, top=40, bottom=0, left=0, right=0)
        p = tc.paragraphs[0]; b.para_format(p, line=1.5)
        self.run(p, "Payment is due by the date above. Quote the invoice number as the payment reference so it "
                    "reconciles on arrival. Invoiced under the agreement and the work order or statement of "
                    "work named in the reference line, whose payment terms govern.", 9, C["ink"])
        p = tc.add_paragraph(); b.para_format(p, before=6, line=1.5)
        self.run(p, "Billing questions: ", 9, C["ink"])
        self.run(p, BILLING_EMAIL, 9, C["stamp"])
        # Xero's pay-online message and link, on the same line: it prints nothing unless payment
        # services are set up, and a paragraph of its own would still take a line when empty
        self.run(p, " ", 9)
        self.field(p, "PaymentMessageAndUrl", size=9, color=C["stamp"])
        last = len(t.rows) - 1
        for ri, r in enumerate(t.rows):
            for c in r.cells:
                for pp in c.paragraphs:
                    pp.paragraph_format.keep_with_next = ri < last

    def terms(self):
        pass  # set beside the remittance details in totals()

    def closing(self):
        pass  # the closing line sits in the footer, above the rule, so it never forces a page


    def footer(self):
        f = self.doc.sections[0].footer
        f.is_linked_to_previous = False
        for p in list(f.paragraphs):
            p._p.getparent().remove(p._p)
        p = f.add_paragraph(); b.para_format(p, after=8, line=1.0)
        self.run(p, BRAND["closing"], 9.75, C["ink_mute"]).italic = True
        t = f.add_table(rows=1, cols=3, width=Inches(CONTENT))
        b.table_no_borders(t); b.table_zero_margins(t)
        b.table_fixed(t, [Inches(1.9), Inches(CONTENT - 3.8), Inches(1.9)])
        tw = t._tbl.tblPr.find(qn("w:tblW"))
        tw.set(qn("w:type"), "pct"); tw.set(qn("w:w"), "5000")
        c0, c1, c2 = t.rows[0].cells
        for c in (c0, c1, c2):
            b.cell_borders(c, top=(C["rule"], 4))
            b.cell_margins(c, top=110, bottom=0, left=0, right=0)
        p = c0.paragraphs[0]; b.para_format(p, line=1.0)
        self.run(p, "C9D", 9, C["stamp"], bold=True)
        self.run(p, " Consulting", 9, C["ink_bright"], bold=True)
        p = c1.paragraphs[0]; b.para_format(p, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER)
        self.run(p, BRAND["attribution"], 9, C["ink_mute"])
        p = c2.paragraphs[0]; b.para_format(p, line=1.0, align=WD_ALIGN_PARAGRAPH.RIGHT)
        self.run(p, "c9d.consulting", 9, C["ink_dim"])
        tail = f.add_paragraph(); b.para_format(tail, line=0.5)

    def build(self, out):
        self.chrome()
        self.masthead()
        self.parties()
        self.facts()
        self.amount_band()
        self.line_items()
        self.totals()
        self.terms()
        self.closing()
        # Word needs a paragraph after a final table; renderers add a full-height one if it is
        # missing, which can push an empty second page. Give it one of exact 1pt height.
        tail = self.spacer(1)
        r = tail.add_run(""); r.font.size = Pt(1)
        self.footer()
        PPR = ["pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr", "widowControl", "numPr",
               "suppressLineNumbers", "pBdr", "shd", "tabs", "suppressAutoHyphens", "kinsoku", "wordWrap",
               "overflowPunct", "topLinePunct", "autoSpaceDE", "autoSpaceDN", "bidi", "adjustRightInd",
               "snapToGrid", "spacing", "ind", "contextualSpacing", "mirrorIndents", "suppressOverlap", "jc",
               "textDirection", "textAlignment", "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr",
               "sectPr", "pPrChange"]
        ftr = self.doc.sections[0].footer._element
        for root in (self.doc.element, ftr):
            b.schema_order(root)
            for el in root.iter(qn("w:pPr")):
                rank = {qn("w:" + n): i for i, n in enumerate(PPR)}
                kids = sorted(list(el), key=lambda k: rank.get(k.tag, len(PPR)))
                for k in kids: el.remove(k)
                for k in kids: el.append(k)
        z = self.doc.settings.element.find(qn("w:zoom"))
        if z is not None:
            z.set(qn("w:percent"), "100")
        self.doc.core_properties.title = "C9D Consulting Invoice"
        self.doc.core_properties.author = "C9D Consulting"
        self.doc.save(out)


if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    assert mode in ("template", "sample")
    priv = sys.argv[3] if len(sys.argv) > 3 else os.environ.get("C9D_INVOICE_PRIVATE")
    if priv:
        import json
        PRIVATE.update(json.load(open(priv, encoding="utf8")))
    prepare_logo()
    Inv(mode).build(out)
    print("wrote", out)
