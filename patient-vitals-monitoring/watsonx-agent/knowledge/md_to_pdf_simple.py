#!/usr/bin/env python3
"""
Simple markdown to PDF converter using reportlab.
"""

import re
import sys
from pathlib import Path

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Preformatted
    from reportlab.lib.enums import TA_LEFT, TA_CENTER
except ImportError:
    print("Installing reportlab...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "reportlab", "--quiet"])
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Preformatted
    from reportlab.lib.enums import TA_LEFT, TA_CENTER

def parse_markdown_to_pdf(md_file, pdf_file):
    """Convert markdown file to PDF."""
    
    # Read markdown content
    with open(md_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Create PDF
    doc = SimpleDocTemplate(
        pdf_file,
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=18,
    )
    
    # Define styles
    styles = getSampleStyleSheet()
    
    # Custom styles
    styles.add(ParagraphStyle(
        name='CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor='#2c3e50',
        spaceAfter=12,
        spaceBefore=12,
    ))
    
    styles.add(ParagraphStyle(
        name='CustomHeading1',
        parent=styles['Heading1'],
        fontSize=18,
        textColor='#34495e',
        spaceAfter=10,
        spaceBefore=10,
    ))
    
    styles.add(ParagraphStyle(
        name='CustomHeading2',
        parent=styles['Heading2'],
        fontSize=14,
        textColor='#34495e',
        spaceAfter=8,
        spaceBefore=8,
    ))
    
    styles.add(ParagraphStyle(
        name='CustomHeading3',
        parent=styles['Heading3'],
        fontSize=12,
        textColor='#7f8c8d',
        spaceAfter=6,
        spaceBefore=6,
    ))
    
    styles.add(ParagraphStyle(
        name='CustomCode',
        parent=styles['Code'],
        fontSize=9,
        leftIndent=20,
        rightIndent=20,
        spaceAfter=6,
        spaceBefore=6,
    ))
    
    # Build story
    story = []
    lines = content.split('\n')
    i = 0
    in_code_block = False
    code_lines = []
    
    while i < len(lines):
        line = lines[i]
        
        # Handle code blocks
        if line.strip().startswith('```'):
            if in_code_block:
                # End code block
                code_text = '\n'.join(code_lines)
                story.append(Preformatted(code_text, styles['CustomCode']))
                story.append(Spacer(1, 0.2*inch))
                code_lines = []
                in_code_block = False
            else:
                # Start code block
                in_code_block = True
            i += 1
            continue
        
        if in_code_block:
            code_lines.append(line)
            i += 1
            continue
        
        # Skip empty lines
        if not line.strip():
            if story and not isinstance(story[-1], Spacer):
                story.append(Spacer(1, 0.1*inch))
            i += 1
            continue
        
        # Handle horizontal rules
        if line.strip() == '---':
            story.append(Spacer(1, 0.2*inch))
            i += 1
            continue
        
        # Handle headings
        if line.startswith('# '):
            text = line[2:].strip()
            story.append(Paragraph(text, styles['CustomTitle']))
            story.append(Spacer(1, 0.1*inch))
        elif line.startswith('## '):
            text = line[3:].strip()
            story.append(Paragraph(text, styles['CustomHeading1']))
            story.append(Spacer(1, 0.1*inch))
        elif line.startswith('### '):
            text = line[4:].strip()
            story.append(Paragraph(text, styles['CustomHeading2']))
            story.append(Spacer(1, 0.05*inch))
        elif line.startswith('#### '):
            text = line[5:].strip()
            story.append(Paragraph(text, styles['CustomHeading3']))
            story.append(Spacer(1, 0.05*inch))
        else:
            # Regular paragraph
            # Handle inline code
            text = line.strip()
            text = text.replace('`', '<font face="Courier">')
            text = text.replace('`', '</font>')
            
            # Handle bold
            text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
            
            # Handle italic
            text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', text)
            
            # Handle bullet points
            if text.startswith('- '):
                text = '• ' + text[2:]
                story.append(Paragraph(text, styles['Normal']))
            elif re.match(r'^\d+\. ', text):
                story.append(Paragraph(text, styles['Normal']))
            else:
                story.append(Paragraph(text, styles['Normal']))
        
        i += 1
    
    # Build PDF
    doc.build(story)
    print(f"✓ Created {pdf_file}")

def main():
    """Main function."""
    markdown_files = [
        'clinical-thresholds.md',
        'intervention-guidelines.md',
        'notification-rules.md'
    ]
    
    print("Converting markdown files to PDF using reportlab...\n")
    
    for md_file in markdown_files:
        if not Path(md_file).exists():
            print(f"Warning: {md_file} not found, skipping...")
            continue
        
        pdf_file = md_file.replace('.md', '.pdf')
        print(f"Converting {md_file}...")
        
        try:
            parse_markdown_to_pdf(md_file, pdf_file)
        except Exception as e:
            print(f"✗ Error converting {md_file}: {e}")
    
    print("\n✓ Conversion complete!")

if __name__ == '__main__':
    main()

# Made with Bob
