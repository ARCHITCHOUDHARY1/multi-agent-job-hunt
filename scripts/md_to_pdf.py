"""
Convert Markdown to PDF using markdown2pdf or reportlab
For Multi-Agent Job Hunt System Documentation
"""
import subprocess
import os
import sys

def convert_with_markdown2():
    """Try using markdown2 + reportlab"""
    try:
        from markdown2 import markdown
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        
        print("📄 Converting with reportlab...")
        
        md_file = "COMPLETE_SYSTEM_DOCUMENTATION.md"
        pdf_file = "COMPLETE_SYSTEM_DOCUMENTATION.pdf"
        
        # Read markdown
        with open(md_file, 'r', encoding='utf-8') as f:
            md_content = f.read()
        
        # Convert to HTML
        html_content = markdown(md_content)
        
        # Create PDF
        doc = SimpleDocTemplate(pdf_file, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        # Simple conversion (basic)
        for line in md_content.split('\n'):
            if line.strip():
                story.append(Paragraph(line, styles['Normal']))
                story.append(Spacer(1, 0.2*inch))
        
        doc.build(story)
        print(f"✅ PDF created: {pdf_file}")
        return True
        
    except ImportError:
        print("❌ reportlab not installed")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def convert_with_pdfkit():
    """Try using pdfkit"""
    try:
        import pdfkit
        import markdown
        
        print("📄 Converting with pdfkit...")
        
        md_file = "COMPLETE_SYSTEM_DOCUMENTATION.md"
        pdf_file = "COMPLETE_SYSTEM_DOCUMENTATION.pdf"
        
        # Read and convert markdown to HTML
        with open(md_file, 'r', encoding='utf-8') as f:
            md_content = f.read()
        
        html_content = markdown.markdown(md_content)
        
        # Add CSS
        html_with_style = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                h1 {{ color: #2c3e50; border-bottom: 3px solid #3498db; }}
                h2 {{ color: #34495e; margin-top: 30px; }}
                code {{ background: #f4f4f4; padding: 2px 5px; }}
                pre {{ background: #f4f4f4; padding: 15px; overflow-x: auto; }}
            </style>
        </head>
        <body>
            {html_content}
        </body>
        </html>
        """
        
        pdfkit.from_string(html_with_style, pdf_file)
        print(f"✅ PDF created: {pdf_file}")
        return True
        
    except ImportError:
        print("❌ pdfkit not installed")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def convert_with_pandoc():
    """Try using pandoc command"""
    try:
        print("📄 Converting with pandoc...")
        
        result = subprocess.run([
            'pandoc',
            'COMPLETE_SYSTEM_DOCUMENTATION.md',
            '-o', 'COMPLETE_SYSTEM_DOCUMENTATION.pdf',
            '--metadata', 'title=Multi-Agent Job Hunt System Documentation',
            '--toc',
            '--number-sections'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ PDF created: COMPLETE_SYSTEM_DOCUMENTATION.pdf")
            return True
        else:
            print(f"❌ Pandoc error: {result.stderr}")
            return False
            
    except FileNotFoundError:
        print("❌ Pandoc not installed")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    print("=" * 60)
    print("  Multi-Agent Job Hunt System")
    print("  Documentation PDF Generator (Python)")
    print("=" * 60)
    print()
    
    # Try methods in order
    methods = [
        ("Pandoc", convert_with_pandoc),
        ("PDFKit", convert_with_pdfkit),
        ("ReportLab", convert_with_markdown2),
    ]
    
    for method_name, method_func in methods:
        print(f"\nAttempting: {method_name}")
        if method_func():
            print(f"\n{'='*60}")
            print("✅ SUCCESS! PDF generated.")
            print("📄 File: COMPLETE_SYSTEM_DOCUMENTATION.pdf")
            print(f"{'='*60}")
            return
    
    # All methods failed
    print("\n" + "="*60)
    print("❌ All conversion methods failed.")
    print("\nPlease try one of these alternatives:")
    print()
    print("1. Install Pandoc:")
    print("   https://pandoc.org/installing.html")
    print()
    print("2. Install Python packages:")
    print("   pip install markdown pdfkit")
    print("   pip install reportlab markdown2")
    print()
    print("3. Use online converter:")
    print("   https://md2pdf.netlify.app/")
    print()
    print("4. Use VS Code extension:")
    print("   'Markdown PDF' by yzane")
    print("="*60)

if __name__ == "__main__":
    main()
