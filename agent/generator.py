"""
Answer Generator Module
Generates 10-mark VTU-style answers using Google API
"""
import logging
import google.generativeai as genai
from typing import Dict, List
import os
from decouple import config

logger = logging.getLogger(__name__)

# Configure Google API
API_KEY = config('GOOGLE_API_KEY', default='AIzaSyCJNMWF4MH4C38LbbkT3z2d1yxrxvMWNoQ')
genai.configure(api_key=API_KEY)


class AnswerGenerator:
    """Generate answers using Google Generative AI"""
    
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-pro')
        self.answers = {}
    
    def generate_vtu_answer(self, question: Dict) -> Dict:
        """
        Generate a VTU-style 10-mark answer for a question
        """
        try:
            question_text = question.get('text', '')
            question_num = question.get('number', 0)
            marks = question.get('marks', 10)
            question_type = question.get('type', 'General')
            topics = question.get('topics', [])
            
            # Create prompt for VTU-style answer
            prompt = self._create_vtu_prompt(
                question_text, 
                marks, 
                question_type, 
                topics
            )
            
            logger.info(f"Generating answer for question {question_num}")
            
            # Generate answer using Google API
            response = self.model.generate_content(prompt)
            answer_text = response.text
            
            answer_data = {
                'number': question_num,
                'question': question_text,
                'marks': marks,
                'type': question_type,
                'answer': answer_text,
                'topics': topics,
                'has_diagrams': self._detect_diagrams_mention(answer_text),
                'structure': self._analyze_answer_structure(answer_text),
            }
            
            self.answers[question_num] = answer_data
            logger.info(f"Successfully generated answer for question {question_num}")
            
            return answer_data
        
        except Exception as e:
            logger.error(f"Error generating answer: {str(e)}")
            return {
                'number': question.get('number', 0),
                'question': question.get('text', ''),
                'answer': f"Error generating answer: {str(e)}",
                'error': True
            }
    
    def _create_vtu_prompt(self, question: str, marks: int, qtype: str, topics: List[str]) -> str:
        """Create a detailed prompt for VTU-style answer"""
        
        topics_str = ', '.join(topics) if topics else 'relevant topics'
        
        prompt = f"""
You are an expert VTU (Visvesvaraya Technological University) professor with 20 years of experience in engineering education.
Your task is to provide a high-scoring, professional answer for an engineering student.

QUESTION: {question}
MARKS ALLOTTED: {marks} Marks
ANSWER TYPE: {qtype}
KEY TOPICS: {topics_str}

VTU EVALUATION CRITERIA:
- Clarity of explanation
- Use of technical terminology
- Structured approach (Intro, Body, Conclusion)
- Diagrams/Schematics (CRITICAL for full marks)
- Formulas and mathematical derivations (if applicable)

INSTRUCTIONS:
1.  **Format**: Use Markdown. Use Bold for key terms.
2.  **Introduction**: Start with a concise definition or overview of the concept.
3.  **Detailed Explanation**: Break down the answer into logical sections with subheadings. Use bullet points for features, advantages, or steps.
4.  **Diagrams**: Explicitly state where a diagram should be drawn. Format it as:
    [DIAGRAM: Provide a very detailed description of exactly what should be drawn, including labels, arrows, and blocks. This will help the student draw it manually.]
5.  **Technical Depth**: Include relevant protocols, standards, or architectural details.
6.  **Summary**: End with a one-sentence conclusion.

Provide a comprehensive {marks}-mark answer:
"""
        return prompt

    def convert_notes_to_html_content(self, notes_content: str) -> str:
        """
        Convert raw extracted notes text into structured, high-quality study notes
        """
        prompt = f"""
You are an expert educational content creator. I will provide you with raw text extracted from a PDF of student notes.
Your task is to convert this raw text into a professional, well-structured study guide in HTML format.

RAW NOTES TEXT:
{notes_content[:4000]}

REQUIREMENTS:
1.  **Structure**: Organise the content into logical Chapters or Sections.
2.  **Formatting**: Use 📘 for headings, 💡 for key points, and ⚠️ for important notes.
3.  **Detail**: Expand on technical terms to provide better context.
4.  **Aesthetics**: Use high-quality HTML tags (`<h2>`, `<h3>`, `<ul>`, `<strong>`, `<blockquote>`).
5.  **Diagrams**: Where diagrams are described or implied, add a [DIAGRAM: detailed description] placeholder.
6.  **Summary**: Include a "Quick Revision" section at the end of each major topic.

Output ONLY the structured HTML body content (no <html> or <body> tags):
"""
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            logger.error(f"Error converting notes: {str(e)}")
            return f"<p>Error during conversion: {str(e)}</p><div>{notes_content}</div>"
    
    def _detect_diagrams_mention(self, answer: str) -> bool:
        """Detect if answer mentions diagrams"""
        diagram_keywords = ['diagram', '[diagram:', 'figure', 'graph', 'flowchart', 'table', 'chart', 'illustration']
        answer_lower = answer.lower()
        return any(keyword in answer_lower for keyword in diagram_keywords)
    
    def _analyze_answer_structure(self, answer: str) -> Dict:
        """Analyze the structure of generated answer"""
        lines = answer.split('\n')
        paragraphs = [p for p in lines if p.strip()]
        
        structure = {
            'total_lines': len(lines),
            'paragraph_count': len(paragraphs),
            'has_introduction': any(word in answer.lower() for word in ['introduction', 'introduction:', 'overview']),
            'has_conclusion': any(word in answer.lower() for word in ['conclusion', 'summary', 'hence']),
            'has_examples': any(word in answer.lower() for word in ['example', 'for instance', 'such as', 'like']),
            'has_formulas': any(char in answer for char in ['∑', '∏', '×', '÷', '=', '±', '∞']) or any(word in answer.lower() for word in ['formula', 'equation']),
        }
        
        return structure
    
    def generate_batch_answers(self, questions: List[Dict]) -> Dict:
        """Generate answers for multiple questions"""
        answers = {}
        
        for question in questions:
            answer = self.generate_vtu_answer(question)
            answers[question.get('number', 0)] = answer
        
        logger.info(f"Generated answers for {len(answers)} questions")
        return answers
    
    def improve_answer(self, question_num: int, feedback: str) -> Dict:
        """
        Improve an answer based on user feedback
        """
        if question_num not in self.answers:
            logger.error(f"Answer {question_num} not found")
            return None
        
        original_answer = self.answers[question_num]
        question_text = original_answer['question']
        
        # Create improvement prompt
        improvement_prompt = f"""
ORIGINAL QUESTION: {question_text}

ORIGINAL ANSWER:
{original_answer['answer']}

USER FEEDBACK FOR IMPROVEMENT:
{feedback}

Please improve the answer based on the user feedback. Keep the improved answer as a {original_answer['marks']}-mark VTU examination answer.
Include all previous content that was good, and specifically address the feedback provided.
"""
        
        try:
            response = self.model.generate_content(improvement_prompt)
            improved_answer = response.text
            
            # Update the answer
            self.answers[question_num]['answer'] = improved_answer
            self.answers[question_num]['improved'] = True
            self.answers[question_num]['improvement_feedback'] = feedback
            
            logger.info(f"Successfully improved answer for question {question_num}")
            
            return self.answers[question_num]
        
        except Exception as e:
            logger.error(f"Error improving answer: {str(e)}")
            return None
    
    def get_answer(self, question_num: int) -> Dict:
        """Retrieve a generated answer"""
        return self.answers.get(question_num)
    
    def get_all_answers(self) -> Dict:
        """Get all generated answers"""
        return self.answers
    
    def export_answers(self, format: str = 'dict') -> any:
        """Export answers in different formats"""
        if format == 'dict':
            return self.answers
        elif format == 'list':
            return list(self.answers.values())
        elif format == 'text':
            text_output = []
            for num, answer_data in sorted(self.answers.items()):
                text_output.append(f"\n{'='*60}\n")
                text_output.append(f"Question {num}: {answer_data['question']}\n")
                text_output.append(f"Marks: {answer_data['marks']}\n")
                text_output.append(f"{'-'*60}\n")
                text_output.append(f"{answer_data['answer']}\n")
            return '\n'.join(text_output)
        
        return self.answers
