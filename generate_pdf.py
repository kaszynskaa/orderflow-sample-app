from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable, Table, TableStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT

output = "week5_submission.pdf"

doc = SimpleDocTemplate(
    output,
    pagesize=A4,
    rightMargin=2*cm, leftMargin=2*cm,
    topMargin=1.5*cm, bottomMargin=1.5*cm
)

title_style = ParagraphStyle(
    'Title', fontSize=18, fontName='Helvetica-Bold',
    textColor=colors.HexColor('#1a1a2e'), alignment=TA_CENTER, spaceAfter=10
)
subtitle_style = ParagraphStyle(
    'Subtitle', fontSize=10, fontName='Helvetica',
    textColor=colors.HexColor('#555555'), alignment=TA_CENTER, spaceAfter=10
)
label_style = ParagraphStyle(
    'Label', fontSize=7, fontName='Helvetica-Bold',
    textColor=colors.HexColor('#888888'), alignment=TA_CENTER,
    spaceAfter=1, spaceBefore=8
)
value_style = ParagraphStyle(
    'Value', fontSize=10, fontName='Helvetica',
    textColor=colors.HexColor('#1a1a2e'), alignment=TA_CENTER, spaceAfter=1
)
link_style = ParagraphStyle(
    'Link', fontSize=10, fontName='Helvetica',
    textColor=colors.HexColor('#0066cc'), alignment=TA_CENTER, spaceAfter=1
)
bullet_style = ParagraphStyle(
    'Bullet', fontSize=9, fontName='Helvetica',
    textColor=colors.HexColor('#333333'), alignment=TA_LEFT,
    spaceAfter=2, leading=13, leftIndent=12
)

story = []

# Header
story.append(Paragraph("Week 5 Mini Project", title_style))
story.append(Paragraph("Build a 2-Agent Pipeline &amp; Skills Library · Claude Code Mastery", subtitle_style))
story.append(Spacer(1, 0.2*cm))
story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#1a1a2e')))
story.append(Spacer(1, 0.15*cm))

# Student info as a single row table
info_data = [
    ["STUDENT", "EMAIL", "GITHUB", "DATE"],
    ["Anna Kaszyńska", "kaszynska.a.anna@gmail.com", "kaszynskaa", "2026-06-14"],
]
info_table = Table(info_data, colWidths=[3.75*cm, 5*cm, 3*cm, 2.75*cm])
info_table.setStyle(TableStyle([
    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
    ('FONTSIZE', (0, 0), (-1, 0), 7),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#888888')),
    ('FONTNAME', (0, 1), (-1, 1), 'Helvetica'),
    ('FONTSIZE', (0, 1), (-1, 1), 10),
    ('TEXTCOLOR', (0, 1), (-1, 1), colors.HexColor('#1a1a2e')),
    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
    ('TOPPADDING', (0, 0), (-1, -1), 3),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ('LINEBELOW', (0, 0), (-1, 0), 0, colors.white),
]))
story.append(info_table)

story.append(Spacer(1, 0.15*cm))
story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#cccccc')))

# Repo
story.append(Paragraph("REPOSITORY", label_style))
story.append(Paragraph(
    '<a href="https://github.com/kaszynskaa/orderflow-sample-app" color="#0066cc">'
    'https://github.com/kaszynskaa/orderflow-sample-app</a>',
    link_style
))

story.append(Spacer(1, 0.15*cm))
story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#cccccc')))
story.append(Spacer(1, 0.15*cm))

# Deliverables table
story.append(Paragraph("DELIVERABLES", label_style))
story.append(Spacer(1, 0.1*cm))

table_data = [
    ["File", "Description", "✓"],
    ["agent_architect_prompt.txt", "5-part Architect Agent prompt", "✓"],
    ["agent_second_prompt.txt", "5-part Security Agent prompt", "✓"],
    ["design.md", "Architect Agent output — processor.py", "✓"],
    ["findings.json", "Security Agent output — 9 OWASP findings", "✓"],
    ["fallback_notes.txt", "Pipeline resilience observation", "✓"],
    ["skills/architecture-review/SKILL.md", "Architecture Review Skill v1.0.0", "✓"],
    ["skills/security-audit/SKILL.md", "Security Audit Skill v1.0.0", "✓"],
    ["auth_design.md", "Stretch goal: Architect Agent on auth.py", "✓"],
    ["auth_security_findings.json", "Stretch goal: Security Agent on auth.py", "✓"],
]

table = Table(table_data, colWidths=[6.2*cm, 7.3*cm, 1*cm])
table.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a1a2e')),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
    ('FONTSIZE', (0, 0), (-1, 0), 8),
    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
    ('ALIGN', (2, 0), (2, -1), 'CENTER'),
    ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
    ('FONTSIZE', (0, 1), (-1, -1), 8),
    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
    ('TEXTCOLOR', (2, 1), (2, -1), colors.HexColor('#2e7d32')),
    ('FONTNAME', (2, 1), (2, -1), 'Helvetica-Bold'),
    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dddddd')),
    ('TOPPADDING', (0, 0), (-1, -1), 4),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ('LEFTPADDING', (0, 0), (-1, -1), 7),
    ('RIGHTPADDING', (0, 0), (-1, -1), 7),
]))
story.append(table)

story.append(Spacer(1, 0.15*cm))
story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#cccccc')))
story.append(Spacer(1, 0.1*cm))

# Notes
story.append(Paragraph("NOTES", label_style))
story.append(Paragraph("• Part 1: 2-agent pipeline (Architect + Security) run on payments/processor.py", bullet_style))
story.append(Paragraph("• Part 2: both agent prompts packaged as SKILL.md v1.0.0 with full test tables", bullet_style))
story.append(Paragraph("• Part 3 (stretch goal): pipeline re-run on auth/auth.py — 10 findings, 3 CRITICAL", bullet_style))
story.append(Paragraph("• Human-readable security report generated as auth_security_report.md", bullet_style))

doc.build(story)
print("PDF created:", output)
