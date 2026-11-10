"""
Standalone PDF generator for Week 1: Probability Foundations & Bayesian Thinking.
Self-contained: loads chapter modules via importlib to bypass the '01_...' naming issue.
Run from workspace root: .venv/Scripts/python.exe notes/01_stats_and_async/generate_week1_pdf.py
"""
import os, sys, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod  = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod

styles_mod = load("pdf_styles", os.path.join(HERE, "styles.py"))
ch1 = load("ch1", os.path.join(HERE, "chapters", "chapter1.py"))
ch2 = load("ch2", os.path.join(HERE, "chapters", "chapter2.py"))
ch3 = load("ch3", os.path.join(HERE, "chapters", "chapter3.py"))
ch4 = load("ch4", os.path.join(HERE, "chapters", "chapter4.py"))
ch5 = load("ch5", os.path.join(HERE, "chapters", "chapter5.py"))
ch6 = load("ch6", os.path.join(HERE, "chapters", "chapter6.py"))
ch7 = load("ch7", os.path.join(HERE, "chapters", "chapter7.py"))
ch8 = load("ch8", os.path.join(HERE, "chapters", "chapter8.py"))
ch9 = load("ch9", os.path.join(HERE, "chapters", "chapter9.py"))

# ── patch chapter imports so they reference the already-loaded styles ──
import pdf_styles as _ps
for _m in [ch1,ch2,ch3,ch4,ch5,ch6,ch7,ch8,ch9]:
    _m.STYLES           = _ps.STYLES
    _m.create_callout   = _ps.create_callout
    _m.create_math_box  = _ps.create_math_box
    _m.create_code_block= _ps.create_code_block
    _m.create_styled_table = _ps.create_styled_table

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                 Table, TableStyle, PageBreak, HRFlowable)
from reportlab.pdfgen import canvas as canvas_mod

STYLES = _ps.STYLES
COLOR_PRIMARY = _ps.COLOR_PRIMARY
COLOR_BORDER  = _ps.COLOR_BORDER
COLOR_MUTED   = _ps.COLOR_MUTED

# ── Numbered Canvas ──────────────────────────────────────────────────────
class NumberedCanvas(canvas_mod.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        n = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._decorate(n)
            super().showPage()
        super().save()

    def _decorate(self, total):
        if self._pageNumber == 1:
            return
        self.saveState()
        self.setFont("Helvetica", 7.5)
        self.setFillColor(colors.HexColor("#718096"))
        self.drawString(54, 752, "WEEK 1: PROBABILITY FOUNDATIONS & BAYESIAN THINKING FOR AI LEADS")
        self.drawRightString(558, 752, "6-MONTH AI MASTERY ROADMAP")
        self.setStrokeColor(colors.HexColor("#CBD5E0"))
        self.setLineWidth(0.5)
        self.line(54, 746, 558, 746)
        self.line(54, 46, 558, 46)
        self.drawString(54, 33, "PERSONAL STUDY GUIDE — LEAD AI ENGINEER PREP")
        self.drawRightString(558, 33, f"Page {self._pageNumber} of {total}")
        self.restoreState()

# ── Cover Page ───────────────────────────────────────────────────────────
def build_cover():
    s = []
    s.append(Spacer(1, 1.1*inch))
    s.append(HRFlowable(width="100%", thickness=4, color=COLOR_PRIMARY, spaceAfter=10))
    s.append(Paragraph("WEEK 1", STYLES['SubsectionHeader']))
    s.append(Paragraph("Probability Foundations &amp;<br/>Bayesian Thinking", STYLES['DocTitle']))
    s.append(Spacer(1, 4))
    s.append(Paragraph("For Modern AI Engineering &amp; Autonomous Agents", STYLES['DocSubtitle']))
    s.append(HRFlowable(width="100%", thickness=1, color=COLOR_BORDER, spaceAfter=14))

    info = [
        ["Series",      "6-Month Lead AI Engineer Mastery Roadmap"],
        ["Module",      "Month 1 — Week 1: Probability &amp; Bayesian Foundations"],
        ["Depth",       "Graduate Textbook Level with Production ML &amp; Agentic AI Applications"],
        ["Target Role", "Lead AI/ML Engineer — 6-Month Interview Preparation Track"],
        ["Capstone",    "Vani / Saheli — AI-powered Hindi-to-English Voice &amp; Text Tutor"],
    ]
    rows = [[Paragraph(f"<b>{r[0]}</b>", STYLES['TableCell']),
             Paragraph(r[1], STYLES['TableCell'])] for r in info]
    t = Table(rows, colWidths=[100, 404])
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(0,-1),colors.HexColor("#EFF6FF")),
        ('BOX',(0,0),(-1,-1),0.5,COLOR_BORDER),
        ('GRID',(0,0),(-1,-1),0.5,COLOR_BORDER),
        ('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),
        ('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
    ]))
    s.append(t)
    s.append(Spacer(1, 18))
    s.append(Paragraph("Chapter Overview", STYLES['SectionHeader']))

    chaps = [
        ("Chapter","Title","Key Concepts"),
        ("1","Epistemology &amp; Formal Foundations","Frequentist vs Bayesian, Sigma-Algebras, Kolmogorov Axioms, Inequalities"),
        ("2","Conditional Probability &amp; Independence","Geometric Conditioning, Colliders, D-Separation, Chain Rule, Transformers"),
        ("3","Bayes' Theorem from First Principles","Derivation, Four Pillars, Odds/Logit Form, Conjugate Priors, Sequential Update"),
        ("4","Diagnostic Case Studies &amp; Paradoxes","False Positive Paradox, Prosecutor's Fallacy, Monty Hall, Simpson's Paradox"),
        ("5","Classical Machine Learning Connection","Naive Bayes, Laplace Smoothing, MAP=Ridge/Lasso, Soft-Thresholding Proof"),
        ("6","The Agentic AI Connection","POMDPs, Belief States, Tool Failure Recovery, Bayesian Optimization"),
        ("7","Rigorous Mathematical Proofs","Radon-Nikodym, BvM Theorem, Ridge/Lasso Derivations, MLE=KL Divergence"),
        ("8","Production Python Labs","Bayesian Engine, Gaussian NB from Scratch, Agent Belief Tracker"),
        ("9","Lead AI Engineer Practice Set","30 fully-solved interview problems across all topics"),
    ]
    hdr = [Paragraph(f"<b>{c}</b>", STYLES['TableHeader']) for c in chaps[0]]
    rows2 = [hdr]
    for ch in chaps[1:]:
        rows2.append([Paragraph(ch[0], STYLES['TableCell']),
                      Paragraph(ch[1], STYLES['TableCell']),
                      Paragraph(ch[2], STYLES['TableCell'])])
    ct = Table(rows2, colWidths=[42, 170, 292])
    zebra = []
    for i in range(1, len(rows2)):
        if i % 2 == 0:
            zebra.append(('BACKGROUND',(0,i),(-1,i),colors.HexColor("#F8FAFC")))
    ct.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),COLOR_PRIMARY),
        ('BOX',(0,0),(-1,-1),0.5,COLOR_BORDER),
        ('GRID',(0,0),(-1,-1),0.5,COLOR_BORDER),
        ('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),
        ('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
    ] + zebra))
    s.append(ct)
    s.append(Spacer(1, 18))
    s.append(HRFlowable(width="100%", thickness=2, color=COLOR_PRIMARY, spaceBefore=8))
    s.append(Spacer(1, 6))
    s.append(Paragraph("Reading: MacKay Ch. 1-2 · Think Bayes Ch. 1-3 · Kolmogorov (1933) · Jaynes (2003)", STYLES['DocSubtitle']))
    s.append(PageBreak())
    return s

# ── Build & Write PDF ────────────────────────────────────────────────────
def main():
    out = os.path.join(HERE, "Week1_Probability_and_Bayesian_Foundations.pdf")
    doc = SimpleDocTemplate(
        out, pagesize=letter,
        leftMargin=54, rightMargin=54, topMargin=62, bottomMargin=58,
        title="Week 1: Probability Foundations & Bayesian Thinking",
        author="AI Mastery Roadmap — Lead AI Engineer Track",
    )

    story = build_cover()
    story += ch1.build_chapter1()
    story += ch2.build_chapter2()
    story += ch3.build_chapter3()
    story += ch4.build_chapter4()
    story += ch5.build_chapter5()
    story += ch6.build_chapter6()
    story += ch7.build_chapter7()
    story += ch8.build_chapter8()
    story += ch9.build_chapter9()

    print(f"Assembling {len(story)} story elements ...")
    doc.build(story, canvasmaker=NumberedCanvas)
    size_kb = os.path.getsize(out) / 1024
    print(f"\nSUCCESS  ->  {out}")
    print(f"File size: {size_kb:.1f} KB")

if __name__ == "__main__":
    main()
