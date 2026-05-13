#!/usr/bin/env python3
"""
Convert markdown knowledge documents to PDF format.
"""

import os
import sys

def convert_with_markdown2_weasyprint():
    """Convert using markdown2 and weasyprint."""
    try:
        import markdown2
        from weasyprint import HTML, CSS
        from weasyprint.text.fonts import FontConfiguration
        
        # Define CSS for better PDF formatting
        css_content = """
        @page {
            size: letter;
            margin: 1in;
        }
        body {
            font-family: 'Helvetica', 'Arial', sans-serif;
            font-size: 11pt;
            line-height: 1.6;
            color: #333;
        }
        h1 {
            color: #2c3e50;
            font-size: 24pt;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
            margin-top: 20px;
        }
        h2 {
            color: #34495e;
            font-size: 18pt;
            margin-top: 20px;
            border-bottom: 1px solid #bdc3c7;
            padding-bottom: 5px;
        }
        h3 {
            color: #34495e;
            font-size: 14pt;
            margin-top: 15px;
        }
        h4 {
            color: #7f8c8d;
            font-size: 12pt;
            margin-top: 10px;
        }
        code {
            background-color: #f4f4f4;
            padding: 2px 5px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
            font-size: 10pt;
        }
        pre {
            background-color: #f4f4f4;
            padding: 10px;
            border-radius: 5px;
            border-left: 3px solid #3498db;
            overflow-x: auto;
        }
        pre code {
            background-color: transparent;
            padding: 0;
        }
        ul, ol {
            margin-left: 20px;
        }
        li {
            margin-bottom: 5px;
        }
        table {
            border-collapse: collapse;
            width: 100%;
            margin: 15px 0;
        }
        th, td {
            border: 1px solid #ddd;
            padding: 8px;
            text-align: left;
        }
        th {
            background-color: #3498db;
            color: white;
        }
        hr {
            border: none;
            border-top: 1px solid #bdc3c7;
            margin: 20px 0;
        }
        blockquote {
            border-left: 4px solid #3498db;
            padding-left: 15px;
            margin-left: 0;
            color: #555;
            font-style: italic;
        }
        """
        
        font_config = FontConfiguration()
        css = CSS(string=css_content, font_config=font_config)
        
        markdown_files = [
            'clinical-thresholds.md',
            'intervention-guidelines.md',
            'notification-rules.md'
        ]
        
        for md_file in markdown_files:
            if not os.path.exists(md_file):
                print(f"Warning: {md_file} not found, skipping...")
                continue
                
            print(f"Converting {md_file}...")
            
            # Read markdown file
            with open(md_file, 'r', encoding='utf-8') as f:
                markdown_content = f.read()
            
            # Convert markdown to HTML
            html_content = markdown2.markdown(
                markdown_content,
                extras=['tables', 'fenced-code-blocks', 'header-ids']
            )
            
            # Wrap in HTML document
            full_html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8">
                <title>{md_file.replace('.md', '')}</title>
            </head>
            <body>
                {html_content}
            </body>
            </html>
            """
            
            # Convert to PDF
            pdf_file = md_file.replace('.md', '.pdf')
            HTML(string=full_html).write_pdf(pdf_file, stylesheets=[css], font_config=font_config)
            print(f"✓ Created {pdf_file}")
        
        return True
        
    except ImportError as e:
        print(f"Missing required library: {e}")
        return False

def convert_with_pypandoc():
    """Convert using pypandoc (pandoc wrapper)."""
    try:
        import pypandoc
        
        markdown_files = [
            'clinical-thresholds.md',
            'intervention-guidelines.md',
            'notification-rules.md'
        ]
        
        for md_file in markdown_files:
            if not os.path.exists(md_file):
                print(f"Warning: {md_file} not found, skipping...")
                continue
                
            print(f"Converting {md_file}...")
            pdf_file = md_file.replace('.md', '.pdf')
            
            pypandoc.convert_file(
                md_file,
                'pdf',
                outputfile=pdf_file,
                extra_args=[
                    '--pdf-engine=xelatex',
                    '-V', 'geometry:margin=1in',
                    '-V', 'fontsize=11pt'
                ]
            )
            print(f"✓ Created {pdf_file}")
        
        return True
        
    except ImportError:
        print("pypandoc not available")
        return False
    except Exception as e:
        print(f"Error with pypandoc: {e}")
        return False

def main():
    print("Converting markdown files to PDF...\n")
    
    # Try different conversion methods
    if convert_with_markdown2_weasyprint():
        print("\n✓ All PDFs created successfully using markdown2 + weasyprint!")
        return 0
    
    print("\nTrying pypandoc method...")
    if convert_with_pypandoc():
        print("\n✓ All PDFs created successfully using pypandoc!")
        return 0
    
    print("\n✗ Could not convert files. Please install required libraries:")
    print("  pip install markdown2 weasyprint")
    print("  or")
    print("  pip install pypandoc")
    print("  (pypandoc also requires pandoc to be installed on your system)")
    return 1

if __name__ == '__main__':
    sys.exit(main())

# Made with Bob
