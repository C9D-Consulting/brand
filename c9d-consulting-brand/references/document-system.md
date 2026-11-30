# Document System (brand v3.0)

How C9D Consulting documents look: briefs, memos, account research, reports, RFQs, proposals and anything else a person reads for more than a minute. It replaces the dark Dossier treatment for those documents. The Dossier dark ground stays the default for the website, slides, social and short leave-behinds that are meant to match the site.

The reader is a CEO, CFO, principal or board member reading on a laptop, a phone or paper. The job of the design is to get them to the point fast and let them read the rest without effort. Authority comes from clarity, restraint and good evidence, not from costume.

## Why it changed

The v2.3 documents set light text on a near-black ground, used weight-300 headings, put most labels in 10 to 11 px letterspaced mono capitals, and left the left 40 percent of the page as an empty contents rail. Each of those works against the research below.

| Finding | Source | Rule it sets |
| --- | --- | --- |
| Dark text on a light background is read faster and more accurately than the reverse (the positive polarity advantage). It holds for younger and older adults and is linked to display luminance and pupil size. | Buchner, Mayr and Brandt, Ergonomics 52 (2009); Piepenbrock, Mayr, Mund and Buchner, Ergonomics (2013); Piepenbrock, Mayr and Buchner, Ergonomics (2014); NN/g review "Dark Mode vs. Light Mode" (Budiu, 2020) | Paper ground, dark ink |
| Readability and comprehension keep improving as text grows up to about 18 px; 10 and 12 px impaired comprehension. Line spacing had little effect within normal ranges. | Rello, Pielot and Marcos, "Make It Big!", ACM CHI 2016 | 17 px body on screen, 11.5 pt in print, no reading text under 13 px |
| Moderate lines of about 55 to 70 characters are read comfortably; very long lines are judged hardest to read. | Dyson and Haselgrove, IJHCS (2001); Dyson and Kipping, Visible Language (1998); Shaikh and Chaparro, HFES (2005) | Body measure about 65 characters |
| Lowercase is read faster than all capitals; capitals had a retarding effect over long reading and were preferred by about 10 percent of readers. | Tinker (1932, 1963); Perea, Rosa and Marcet, Acta Psychologica (2018) | Sentence case everywhere; no letterspaced caps labels in the reading flow |
| Most readers scan first, along headings and the left edge (F and layer-cake patterns). Meaningful headings, bolded lead-ins, lists and one idea per paragraph make scanning work. | Nielsen Norman Group eyetracking, "How People Read Online" (2006, 2017, 2020) | Summary first, plain numbered headings, label column for lead-in paragraphs |
| Text contrast of at least 4.5:1 for normal text and 3:1 for non-text marks. | WCAG 2.1 SC 1.4.3 and 1.4.11 | Every ink token passes AA on the ground it sits on |

## The rules

1. **Paper ground.** Documents use the `document` palette in `tokens.json`: warm paper `#fbf9f4` on screen, white in print, ink `#2a2620` (14.3:1). Dark mode is opt-in with `mode: dark` and is not used for anything read at length.
2. **Reading size.** Body 17 px on screen and 11.5 pt in print, line height 1.5 to 1.6, regular weight. Tables 15 px on screen and 10 pt in print. Nothing a reader must read sits below 13 px.
3. **Measure.** Paragraphs and lists hold about 65 characters. Tables and the summary may run the full column.
4. **Headings with weight.** Inter Tight 600, sentence case. Section numbers are a plain amber numeral before the title ("1 Bottom line"), not a "SECTION 01" eyebrow. Weight 300 is not used in documents.
5. **Summary first.** The italic line under the title renders as the Summary panel. Every brief opens with the answer, then the detail (bottom line up front).
6. **Lead-in paragraphs become a label column.** A paragraph that starts with a bold label ("**The ask.** ...") renders as a two-column row: label on the left, text on the right. A list right after it belongs to the same row. This is what makes a brief scannable.
7. **Mono is for identifiers only.** JetBrains Mono appears on code and file identifiers, never on labels, headings or table headers. Status words in tables (VERIFIED, REPORTED) render as quiet sentence-case tags.
8. **One accent, used sparingly.** Text amber `#a44d1a` (5.5:1) marks section numbers, list numbers, links and the classification tag. Brand amber `#d6743a` appears only as a non-text mark: the Summary bar and bullets. Classified red stays reserved for refusals.
9. **Quiet chrome.** One masthead line: wordmark, version, classification tag. Title, subtitle and a three-fact row (prepared for, prepared by, version) instead of a full-screen cover. File ID moves to the footer. In PDF, a running header carries the title and classification and the footer carries the attribution, file ID and page number.
10. **Locked brand elements stay.** "C9D Consulting" in full, the wordmark with C9D in amber, "A practice of Brandon Wilburn" on every document, and the closing line "Coordinated, not improvised." in the footer.

## How to build

The markdown dialect does not change. Existing sources build in the new style without edits.

- HTML page or Artifact: `python3 generators/c9d_html_build.py build source.md out.html [--artifact]`, then `check`.
- PDF: `python3 generators/c9d_pdf_build.py source.md out.pdf --verify`. Document mode is the default and renders the same page as the HTML build, so screen, print and PDF share one design. `--mode screen` and `--mode print` keep the v2.3 layouts for legacy pieces.
- Word: `c9d_docx_build.py` is not yet aligned to this system; align it next.

## Sources

- Buchner, A., Mayr, S. and Brandt, M. (2009). The advantage of positive text-background polarity is due to high display luminance. Ergonomics 52.
- Piepenbrock, C., Mayr, S., Mund, I. and Buchner, A. (2013). Positive display polarity is advantageous for both younger and older adults. Ergonomics. https://doi.org/10.1080/00140139.2013.790485
- Piepenbrock, C., Mayr, S. and Buchner, A. (2014). Smaller pupil size and better proofreading performance with positive than with negative polarity displays. Ergonomics. https://doi.org/10.1080/00140139.2014.948496
- Budiu, R. (2020). Dark Mode vs. Light Mode: Which Is Better? Nielsen Norman Group. https://www.nngroup.com/articles/dark-mode/
- Rello, L., Pielot, M. and Marcos, M.-C. (2016). Make It Big! The Effect of Font Size and Line Spacing on Online Readability. CHI 2016, 3637 to 3648.
- Dyson, M. C. and Haselgrove, M. (2001). The influence of reading speed and line length on the effectiveness of reading from screen. International Journal of Human-Computer Studies 54.
- Dyson, M. C. and Kipping, G. J. (1998). The effects of line length and method of movement on patterns of reading from screen. Visible Language 32.
- Tinker, M. A. (1963). Legibility of Print. Iowa State University Press.
- Perea, M., Rosa, E. and Marcet, A. (2018). Where is the locus of the lowercase advantage during sentence reading? Acta Psychologica.
- Pernice, K. (2017). F-Shaped Pattern of Reading on the Web: Misunderstood, But Still Relevant. Nielsen Norman Group. https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/
- W3C (2018). Web Content Accessibility Guidelines 2.1, SC 1.4.3 and 1.4.11.
