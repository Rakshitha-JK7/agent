"""
Content Analyzer Module
Analyzes and categorizes questions and content
"""
import logging
import re
from typing import List, Dict
from collections import Counter

logger = logging.getLogger(__name__)


class ContentAnalyzer:
    """Analyze content and extract questions"""
    
    def __init__(self):
        self.questions = []
        self.categories = {}
    
    def analyze_questions(self, text: str) -> List[Dict]:
        """Analyze and extract questions from text"""
        questions = []
        
        # Split by question markers
        question_blocks = self._split_questions(text)
        
        for idx, block in enumerate(question_blocks):
            question_data = self._parse_question(block, idx + 1)
            if question_data:
                questions.append(question_data)
        
        self.questions = questions
        logger.info(f"Analyzed {len(questions)} questions")
        return questions
    
    def _split_questions(self, text: str) -> List[str]:
        """Split text into individual questions"""
        # Pattern for question markers
        pattern = r'(?:^|\n)(?:Q\.?\s*\d+|Q\)\s*\d+|Question\s*\d+|\d+\.)\s*'
        
        blocks = re.split(pattern, text)
        # Remove empty blocks
        return [block.strip() for block in blocks if block.strip()]
    
    def _parse_question(self, text: str, question_num: int) -> Dict:
        """Parse individual question"""
        lines = text.split('\n')
        
        question = {
            'number': question_num,
            'text': '',
            'marks': self._extract_marks(text),
            'type': self._detect_question_type(text),
            'options': self._extract_options(text),
            'difficulty': self._estimate_difficulty(text),
            'topics': self._extract_topics(text),
        }
        
        # Get question text (usually first few lines)
        question_text_lines = []
        for line in lines:
            if not re.match(r'^[a-dA-D]\)', line.strip()):  # Skip options
                question_text_lines.append(line)
            if len(question_text_lines) >= 3:  # Usually question is 1-3 lines
                break
        
        question['text'] = ' '.join(question_text_lines).strip()
        
        if not question['text']:
            return None
        
        return question
    
    def _extract_marks(self, text: str) -> int:
        """Extract marks from question"""
        # Look for marks pattern: "10 marks", "[10]", "(10)", "10M"
        patterns = [
            r'(\d+)\s*marks?',
            r'\[(\d+)\]',
            r'\((\d+)\)',
            r'(\d+)[Mm]',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                marks = int(match.group(1))
                if marks in [2, 5, 10, 15, 20]:  # Valid VTU marks
                    return marks
        
        return 10  # Default to 10 marks
    
    def _detect_question_type(self, text: str) -> str:
        """Detect question type"""
        text_lower = text.lower()
        
        if any(word in text_lower for word in ['choose', 'which', 'a)', 'b)', 'c)', 'd)']):
            return 'MCQ'
        elif any(word in text_lower for word in ['true', 'false', 'yes', 'no']):
            return 'True/False'
        elif any(word in text_lower for word in ['short', 'answer', 'state', 'define']):
            return 'Short Answer'
        elif any(word in text_lower for word in ['explain', 'discuss', 'elaborate', 'write']):
            return 'Long Answer'
        else:
            return 'General'
    
    def _extract_options(self, text: str) -> List[str]:
        """Extract MCQ options"""
        options = []
        pattern = r'^[a-dA-D]\)\s*(.+?)$'
        
        for line in text.split('\n'):
            match = re.match(pattern, line)
            if match:
                options.append(match.group(1).strip())
        
        return options if options else []
    
    def _estimate_difficulty(self, text: str) -> str:
        """Estimate question difficulty"""
        # Easy questions
        easy_keywords = ['define', 'state', 'list', 'what is', 'describe']
        # Medium questions
        medium_keywords = ['explain', 'discuss', 'how', 'why', 'analyze']
        # Hard questions
        hard_keywords = ['design', 'implement', 'compare', 'evaluate', 'justify']
        
        text_lower = text.lower()
        
        easy_count = sum(1 for keyword in easy_keywords if keyword in text_lower)
        medium_count = sum(1 for keyword in medium_keywords if keyword in text_lower)
        hard_count = sum(1 for keyword in hard_keywords if keyword in text_lower)
        
        if hard_count > medium_count and hard_count > easy_count:
            return 'Hard'
        elif medium_count > easy_count:
            return 'Medium'
        else:
            return 'Easy'
    
    def _extract_topics(self, text: str) -> List[str]:
        """Extract related topics from question"""
        # Common technical terms in Computer Networks
        cn_topics = {
            'TCP': ['tcp', 'transmission', 'control', 'protocol'],
            'UDP': ['udp', 'datagram', 'user', 'transport'],
            'IP': ['ip', 'internet', 'protocol', 'ipv4', 'ipv6'],
            'DNS': ['dns', 'domain', 'name', 'server'],
            'HTTP': ['http', 'hypertext', 'transfer', 'web'],
            'Routing': ['routing', 'router', 'route', 'path'],
            'Switching': ['switching', 'switch', 'packet', 'frame'],
            'Security': ['security', 'encryption', 'ssl', 'https'],
            'OSI Model': ['osi', 'layer', 'model', 'protocol'],
            'Congestion': ['congestion', 'flow', 'control', 'window'],
        }
        
        text_lower = text.lower()
        found_topics = []
        
        for topic, keywords in cn_topics.items():
            if any(keyword in text_lower for keyword in keywords):
                found_topics.append(topic)
        
        return found_topics
    
    def categorize_questions(self) -> Dict[str, List]:
        """Categorize questions by type and difficulty"""
        categorized = {
            'by_type': {},
            'by_difficulty': {},
            'by_marks': {},
        }
        
        for question in self.questions:
            # By type
            qtype = question['type']
            if qtype not in categorized['by_type']:
                categorized['by_type'][qtype] = []
            categorized['by_type'][qtype].append(question)
            
            # By difficulty
            difficulty = question['difficulty']
            if difficulty not in categorized['by_difficulty']:
                categorized['by_difficulty'][difficulty] = []
            categorized['by_difficulty'][difficulty].append(question)
            
            # By marks
            marks = str(question['marks'])
            if marks not in categorized['by_marks']:
                categorized['by_marks'][marks] = []
            categorized['by_marks'][marks].append(question)
        
        self.categories = categorized
        return categorized
    
    def get_question_statistics(self) -> Dict:
        """Get statistics about questions"""
        if not self.questions:
            return {}
        
        total = len(self.questions)
        marks_list = [q['marks'] for q in self.questions]
        types = [q['type'] for q in self.questions]
        difficulties = [q['difficulty'] for q in self.questions]
        
        return {
            'total_questions': total,
            'total_marks': sum(marks_list),
            'average_marks_per_question': sum(marks_list) / total if total > 0 else 0,
            'marks_distribution': dict(Counter(marks_list)),
            'type_distribution': dict(Counter(types)),
            'difficulty_distribution': dict(Counter(difficulties)),
        }
