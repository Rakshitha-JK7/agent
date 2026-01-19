"""
VTU Student Agent Package
Intelligent Question Bank Processor & Answer Generator
"""

__version__ = '1.0.0'
__author__ = 'VTU Educational AI'

from .controller import VTUStudentAgent
from .extractor import PDFExtractor
from .cleaner import TextCleaner
from .analyzer import ContentAnalyzer
from .generator import AnswerGenerator
from .keyword_agent import KeywordAgent
from .formatter import HTMLFormatter

__all__ = [
    'VTUStudentAgent',
    'PDFExtractor',
    'TextCleaner',
    'ContentAnalyzer',
    'AnswerGenerator',
    'KeywordAgent',
    'HTMLFormatter',
]
