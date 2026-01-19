"""
HTML Formatter Module
Converts answers to professional HTML format
"""
import logging
from typing import Dict, List
from datetime import datetime

logger = logging.getLogger(__name__)


class HTMLFormatter:
    """Format content as professional HTML documents"""
    
    def __init__(self):
        self.html_content = ""
    
    def format_answers_to_html(self, answers: Dict, metadata: Dict = None) -> str:
        """
        Convert answers dictionary to HTML format
        """
        html_parts = []
        
        # Add DOCTYPE and head
        html_parts.append(self._get_html_header(metadata))
        
        # Add body content
        html_parts.append('<body>')
        html_parts.append(self._get_navigation())
        html_parts.append(self._get_table_of_contents(answers))
        
        # Add each answer
        for question_num in sorted(answers.keys()):
            answer_data = answers[question_num]
            html_parts.append(self._format_single_answer(answer_data))
        
        html_parts.append('</body>')
        html_parts.append('</html>')
        
        self.html_content = '\n'.join(html_parts)
        logger.info("Successfully formatted answers to HTML")
        
        return self.html_content
    
    def _get_html_header(self, metadata: Dict = None) -> str:
        """Generate HTML header with premium CSS"""
        title = "VTU Question Bank Answers" if not metadata else metadata.get('title', 'VTU Question Bank Answers')
        
        css = """
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        :root {
            --primary: #6366f1;
            --primary-dark: #4f46e5;
            --secondary: #64748b;
            --accent: #f59e0b;
            --bg-gradient: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
            --card-bg: rgba(255, 255, 255, 0.95);
            --text-main: #1e293b;
            --text-muted: #64748b;
            --glass: rgba(255, 255, 255, 0.03);
            --glass-border: rgba(255, 255, 255, 0.1);
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Inter', sans-serif;
            line-height: 1.7;
            color: var(--text-main);
            background: var(--bg-gradient);
            background-attachment: fixed;
            min-height: 100vh;
            padding: 40px 20px;
        }
        
        .container {
            max-width: 1000px;
            margin: 0 auto;
            background: var(--card-bg);
            box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
            border-radius: 24px;
            overflow: hidden;
            backdrop-filter: blur(10px);
        }
        
        header {
            background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
            color: white;
            padding: 60px 40px;
            text-align: center;
            position: relative;
        }
        
        header h1 {
            font-size: 3em;
            font-weight: 800;
            margin-bottom: 15px;
            letter-spacing: -0.025em;
        }
        
        header p {
            font-size: 1.25em;
            opacity: 0.9;
            max-width: 600px;
            margin: 0 auto;
        }
        
        nav {
            background: rgba(255, 255, 255, 0.8);
            backdrop-filter: blur(12px);
            padding: 20px 0;
            position: sticky;
            top: 0;
            z-index: 100;
            border-bottom: 1px solid rgba(0, 0, 0, 0.05);
        }
        
        nav ul {
            list-style: none;
            display: flex;
            justify-content: center;
            flex-wrap: wrap;
            gap: 32px;
            padding: 0 20px;
        }
        
        nav a {
            color: var(--text-main);
            text-decoration: none;
            font-weight: 600;
            font-size: 0.95em;
            transition: all 0.2s ease;
            position: relative;
        }

        nav a::after {
            content: '';
            position: absolute;
            bottom: -4px;
            left: 0;
            width: 0;
            height: 2px;
            background: var(--primary);
            transition: width 0.2s ease;
        }
        
        nav a:hover {
            color: var(--primary);
        }

        nav a:hover::after {
            width: 100%;
        }
        
        .content {
            padding: 60px 80px;
        }
        
        @media (max-width: 768px) {
            .content {
                padding: 40px 24px;
            }
        }

        .toc {
            background: #f8fafc;
            padding: 32px;
            border-radius: 16px;
            margin-bottom: 48px;
            border: 1px solid #e2e8f0;
        }
        
        .toc h2 {
            color: var(--text-main);
            margin-bottom: 20px;
            font-size: 1.5em;
            font-weight: 700;
        }
        
        .toc ul {
            list-style: none;
            padding-left: 0;
        }
        
        .toc li {
            margin: 12px 0;
        }
        
        .toc a {
            color: var(--primary);
            text-decoration: none;
            font-weight: 500;
            transition: all 0.2s ease;
        }
        
        .toc a:hover {
            color: var(--primary-dark);
            padding-left: 8px;
        }
        
        .question-block {
            margin: 48px 0;
            padding: 40px;
            border: 1px solid #e2e8f0;
            border-radius: 20px;
            background: white;
            page-break-inside: avoid;
            transition: all 0.3s ease;
        }
        
        .question-block:hover {
            border-color: var(--primary);
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.05);
            transform: translateY(-2px);
        }
        
        .question-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 24px;
            flex-wrap: wrap;
            gap: 16px;
        }
        
        .question-number {
            background: var(--text-main);
            color: white;
            padding: 6px 16px;
            border-radius: 12px;
            font-weight: 700;
            font-size: 0.9em;
            text-transform: uppercase;
        }
        
        .question-marks {
            background: #dcfce7;
            color: #166534;
            padding: 6px 16px;
            border-radius: 12px;
            font-weight: 700;
            font-size: 0.9em;
        }
        
        .question-type {
            background: #fef3c7;
            color: #92400e;
            padding: 6px 16px;
            border-radius: 12px;
            font-size: 0.9em;
            font-weight: 700;
        }
        
        .question-text {
            background: #f8fafc;
            padding: 24px;
            border-radius: 16px;
            margin: 24px 0;
            font-size: 1.1em;
            line-height: 1.6;
            font-weight: 600;
            color: var(--text-main);
            border-left: 4px solid var(--primary);
        }
        
        .topics {
            margin: 16px 0;
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
        }
        
        .topic-tag {
            background: #e0e7ff;
            color: var(--primary-dark);
            padding: 4px 12px;
            border-radius: 8px;
            font-size: 0.8em;
            font-weight: 600;
        }
        
        .answer-content {
            margin-top: 32px;
        }
        
        .answer-content h4 {
            color: var(--text-main);
            margin-top: 32px;
            margin-bottom: 16px;
            font-size: 1.25em;
            font-weight: 700;
        }
        
        .answer-content p {
            margin-bottom: 20px;
        }

        .answer-content ol, .answer-content ul {
            margin-left: 24px;
            margin-bottom: 24px;
        }
        
        .answer-content li {
            margin: 12px 0;
        }
        
        .answer-content table {
            width: 100%;
            border-collapse: separate;
            border-spacing: 0;
            margin: 32px 0;
            border-radius: 12px;
            overflow: hidden;
            border: 1px solid #e2e8f0;
        }
        
        .answer-content th, .answer-content td {
            padding: 16px;
            text-align: left;
            border-bottom: 1px solid #e2e8f0;
        }
        
        .answer-content th {
            background: #f8fafc;
            color: var(--text-main);
            font-weight: 700;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }
        
        .answer-content tr:last-child td {
            border-bottom: none;
        }

        .answer-content blockquote {
            border-left: 4px solid #e2e8f0;
            padding: 16px 24px;
            margin: 24px 0;
            background: #f8fafc;
            font-style: italic;
            border-radius: 0 12px 12px 0;
        }
        
        .diagram-placeholder {
            background: #eff6ff;
            border: 2px dashed #3b82f6;
            padding: 32px;
            border-radius: 16px;
            margin: 32px 0;
            text-align: center;
            color: #1d4ed8;
        }

        .diagram-placeholder strong {
            display: block;
            margin-bottom: 8px;
            font-size: 1.1em;
        }
        
        footer {
            padding: 60px 40px;
            text-align: center;
            color: white;
            opacity: 0.7;
            font-size: 0.9em;
        }
        
        @media print {
            body {
                background: white;
                padding: 0;
            }
            .container {
                box-shadow: none;
                max-width: 100%;
            }
            nav {
                display: none;
            }
            .question-block {
                border: 1px solid #eee;
                margin: 20px 0;
            }
        }
        </style>
        """
        
        header = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{title}</title>
            {css}
        </head>
        """
        return header
        
        header = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{title}</title>
            {css}
        </head>
        """
        return header
    
    def _get_navigation(self) -> str:
        """Generate navigation bar"""
        nav = """
        <nav>
            <ul>
                <li><a href="#top">Home</a></li>
                <li><a href="#toc">Questions</a></li>
                <li><a href="#answers">Answers</a></li>
                <li><a href="#bottom">Back to Top</a></li>
            </ul>
        </nav>
        <div class="container">
        """
        return nav
    
    def _get_table_of_contents(self, answers: Dict) -> str:
        """Generate table of contents"""
        toc = ['<div class="content">', '<div id="toc" class="toc">', '<h2>Table of Contents</h2>', '<ul>']
        
        for question_num in sorted(answers.keys()):
            answer_data = answers[question_num]
            question_text = answer_data['question'][:50] + "..." if len(answer_data['question']) > 50 else answer_data['question']
            
            toc.append(f'<li><a href="#question-{question_num}">Question {question_num}: {question_text}</a></li>')
        
        toc.append('</ul>')
        toc.append('</div>')
        toc.append('<div id="answers">')
        
        return '\n'.join(toc)
    
    def _format_single_answer(self, answer_data: Dict) -> str:
        """Format a single answer block"""
        
        question_num = answer_data.get('number', '?')
        question_text = answer_data.get('question', '')
        marks = answer_data.get('marks', 10)
        qtype = answer_data.get('type', 'General')
        topics = answer_data.get('topics', [])
        answer_text = answer_data.get('answer', '')
        has_diagrams = answer_data.get('has_diagrams', False)
        
        topics_html = ''.join([f'<span class="topic-tag">{topic}</span>' for topic in topics])
        
        # Process answer text to format it nicely
        formatted_answer = self._format_answer_text(answer_text)
        
        # Create diagram notice if needed
        diagram_notice = """
        <div class="diagram-placeholder">
            ✎ Note: Diagrams and illustrations should be added here for complete understanding.
            (Use image editing tools or handwritten scans)
        </div>
        """ if has_diagrams else ""
        
        question_block = f"""
        <div class="question-block" id="question-{question_num}">
            <div class="question-header">
                <span class="question-number">Question {question_num}</span>
                <span class="question-marks">{marks} Marks</span>
                <span class="question-type">{qtype}</span>
            </div>
            
            <div class="question-text">
                {question_text}
            </div>
            
            {('<div class="topics">' + topics_html + '</div>') if topics else ''}
            
            <div class="answer-content">
                {formatted_answer}
                {diagram_notice}
            </div>
        </div>
        """
        
        return question_block

    def format_custom_content_to_html(self, content: str, metadata: Dict = None) -> str:
        """
        Convert any custom HTML/markdown content into a professional study material
        """
        html_parts = []
        
        # Add header
        html_parts.append(self._get_html_header(metadata))
        
        html_parts.append('<body>')
        html_parts.append(self._get_navigation())
        html_parts.append('<div class="content">')
        
        # Add header if exists
        title = metadata.get('title', 'Study Material') if metadata else 'Study Material'
        author = metadata.get('author', 'VTU Agent') if metadata else 'VTU Agent'
        date = metadata.get('generated_date', datetime.now().strftime('%Y-%m-%d')) if metadata else datetime.now().strftime('%Y-%m-%d')
        
        html_parts.append(f'<header style="border-radius: 20px; margin-bottom: 40px;"><h1>{title}</h1><p>Created by {author} on {date}</p></header>')
        
        # Add the custom content
        html_parts.append('<div class="answer-content">')
        html_parts.append(content)
        html_parts.append('</div>')
        
        html_parts.append('</div>')
        html_parts.append('<footer>Generated by VTU Student Agent &copy; 2026</footer>')
        html_parts.append('</body>')
        html_parts.append('</html>')
        
        self.html_content = '\n'.join(html_parts)
        return self.html_content
    
    def _format_answer_text(self, text: str) -> str:
        """Format answer text with proper HTML tags"""
        # Replace [DIAGRAM: ...] with diagram placeholders
        import re
        
        text = re.sub(
            r'\[DIAGRAM:\s*(.+?)\]',
            r'<div class="diagram-placeholder">📊 Diagram: \1</div>',
            text,
            flags=re.IGNORECASE
        )
        
        # Convert numbered lists
        text = re.sub(
            r'^(\d+\.\s+)(.+)$',
            r'<li>\2</li>',
            text,
            flags=re.MULTILINE
        )
        
        # Wrap consecutive list items in <ol>
        text = re.sub(
            r'(<li>.*?</li>)',
            lambda m: f'<ol>{m.group(1)}</ol>' if not text.count('<ol>') else m.group(1),
            text,
            flags=re.DOTALL
        )
        
        # Convert bullet points
        text = re.sub(
            r'^[•\-\*]\s+(.+)$',
            r'<li>\1</li>',
            text,
            flags=re.MULTILINE
        )
        
        # Convert bold text
        text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
        
        # Convert italic text
        text = re.sub(r'__(.+?)__', r'<em>\1</em>', text)
        
        # Convert line breaks
        text = text.replace('\n', '<br/>')
        
        # Wrap in paragraphs
        paragraphs = text.split('<br/><br/>')
        formatted = []
        for para in paragraphs:
            if para.strip():
                formatted.append(f'<p>{para}</p>')
        
        return '\n'.join(formatted)
    
    def format_notes_to_html(self, sections: List[Dict], metadata: Dict = None) -> str:
        """Convert notes to HTML format"""
        html_parts = []
        
        # Add header
        html_parts.append(self._get_html_header(metadata))
        
        html_parts.append('<body>')
        html_parts.append(self._get_navigation())
        html_parts.append('<div class="content">')
        
        # Add metadata
        if metadata:
            html_parts.append(self._get_metadata_section(metadata))
        
        # Add sections
        for section in sections:
            html_parts.append(self._format_note_section(section))
        
        html_parts.append('</div>')
        html_parts.append('</body>')
        html_parts.append('</html>')
        
        self.html_content = '\n'.join(html_parts)
        return self.html_content
    
    def _get_metadata_section(self, metadata: Dict) -> str:
        """Generate metadata section"""
        items = []
        for key, value in metadata.items():
            items.append(f'<strong>{key.replace("_", " ").title()}:</strong> {value}')
        
        return f"""
        <div class="metadata">
            {' | '.join(items)}
        </div>
        """
    
    def _format_note_section(self, section: Dict) -> str:
        """Format a note section"""
        heading = section.get('heading', 'Untitled')
        content = section.get('content', [])
        
        content_html = '<br/>'.join(content)
        
        return f"""
        <div class="question-block">
            <h3 style="color: #667eea; margin-bottom: 15px;">{heading}</h3>
            <div class="answer-content">
                {content_html}
            </div>
        </div>
        """
    
    def get_html(self) -> str:
        """Get the generated HTML"""
        return self.html_content
    
    def save_to_file(self, filename: str) -> bool:
        """Save HTML to file"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(self.html_content)
            logger.info(f"HTML saved to {filename}")
            return True
        except Exception as e:
            logger.error(f"Error saving HTML: {str(e)}")
            return False
