"""
Keyword Extraction Agent
Extracts and manages keywords for content
"""
import logging
import re
from typing import List, Set, Dict
from collections import Counter

logger = logging.getLogger(__name__)


class KeywordAgent:
    """Extract and manage keywords from content"""
    
    def __init__(self):
        self.keywords = []
        self.stop_words = self._get_stop_words()
        self.technical_terms = self._get_technical_terms()
    
    def _get_stop_words(self) -> Set[str]:
        """Get common English stop words"""
        return {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'is', 'are', 'be', 'been', 'being',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'should',
            'could', 'can', 'may', 'might', 'must', 'shall', 'that', 'this',
            'these', 'those', 'which', 'who', 'whom', 'what', 'when', 'where',
            'why', 'how', 'as', 'if', 'because', 'while', 'although', 'though',
            'it', 'its', 'we', 'you', 'he', 'she', 'they', 'them', 'their'
        }
    
    def _get_technical_terms(self) -> Dict[str, int]:
        """Get technical terms and their importance scores"""
        return {
            # Network related
            'TCP': 10, 'UDP': 10, 'IP': 10, 'DNS': 9, 'HTTP': 9, 'HTTPS': 9,
            'FTP': 8, 'SMTP': 8, 'POP3': 8, 'IMAP': 8, 'SSH': 8, 'Telnet': 7,
            'router': 9, 'switch': 9, 'gateway': 9, 'bridge': 9, 'repeater': 8,
            'packet': 9, 'frame': 9, 'segment': 9, 'datagram': 9, 'header': 8,
            'congestion': 10, 'flow control': 10, 'error handling': 9, 'retransmission': 9,
            'throughput': 9, 'bandwidth': 9, 'latency': 9, 'jitter': 8, 'delay': 8,
            'OSI': 10, 'model': 8, 'layer': 8, 'protocol': 10, 'stack': 8,
            'MAC': 9, 'address': 9, 'IP address': 10, 'port': 9, 'socket': 9,
            'encryption': 10, 'security': 10, 'authentication': 9, 'firewall': 8,
            'routing': 10, 'switching': 10, 'forwarding': 9, 'bridging': 8,
            'QoS': 9, 'Quality of Service': 10, 'VLAN': 9, 'subnet': 9,
            'broadcast': 9, 'unicast': 9, 'multicast': 9, 'anycast': 8,
        }
    
    def extract_keywords(self, text: str, max_keywords: int = 20) -> List[tuple]:
        """
        Extract keywords from text using TF-IDF and technical term scoring
        Returns list of (keyword, score) tuples
        """
        # Tokenize
        words = self._tokenize(text)
        
        # Filter and score
        scored_words = []
        for word in words:
            score = self._calculate_word_score(word)
            if score > 0:
                scored_words.append((word, score))
        
        # Sort by score and return top keywords
        scored_words.sort(key=lambda x: x[1], reverse=True)
        self.keywords = scored_words[:max_keywords]
        
        logger.info(f"Extracted {len(self.keywords)} keywords")
        return self.keywords
    
    def _tokenize(self, text: str) -> List[str]:
        """Tokenize text into words"""
        # Convert to lowercase and split
        words = re.findall(r'\b[a-z0-9]+(?:[-_/][a-z0-9]+)*\b', text.lower())
        return words
    
    def _calculate_word_score(self, word: str) -> float:
        """Calculate importance score for a word"""
        score = 0
        
        # Check if it's a stop word
        if word in self.stop_words:
            return 0
        
        # Check if it's a technical term
        if word in self.technical_terms:
            score = self.technical_terms[word]
        
        # Score based on word length (longer words often more important)
        if not score:
            if len(word) >= 6:
                score = 3
            elif len(word) >= 4:
                score = 2
            elif len(word) >= 3:
                score = 1
        
        # Boost score for capitalized words
        if word[0].isupper():
            score *= 1.5
        
        return score
    
    def extract_keyphrases(self, text: str, max_phrases: int = 10) -> List[tuple]:
        """Extract key phrases (2-3 word combinations)"""
        sentences = text.split('.')
        phrases = []
        
        for sentence in sentences:
            words = self._tokenize(sentence)
            
            # Create 2-word and 3-word phrases
            for i in range(len(words) - 1):
                if i < len(words) - 2:
                    phrase3 = f"{words[i]} {words[i+1]} {words[i+2]}"
                    if self._is_valid_phrase(phrase3):
                        phrases.append(phrase3)
                
                phrase2 = f"{words[i]} {words[i+1]}"
                if self._is_valid_phrase(phrase2):
                    phrases.append(phrase2)
        
        # Count and score phrases
        phrase_counts = Counter(phrases)
        sorted_phrases = sorted(phrase_counts.items(), key=lambda x: x[1], reverse=True)
        
        return sorted_phrases[:max_phrases]
    
    def _is_valid_phrase(self, phrase: str) -> bool:
        """Check if phrase is valid (not too many stop words)"""
        words = phrase.split()
        stop_count = sum(1 for word in words if word in self.stop_words)
        
        return stop_count < len(words) / 2
    
    def get_topic_keywords(self, text: str, topic: str) -> List[str]:
        """Extract keywords related to a specific topic"""
        topic_lower = topic.lower()
        relevant_terms = {}
        
        for term, score in self.technical_terms.items():
            if topic_lower in term.lower() or term.lower() in topic_lower:
                relevant_terms[term] = score
        
        return sorted(relevant_terms.items(), key=lambda x: x[1], reverse=True)
    
    def create_keyword_index(self, questions: List[Dict]) -> Dict[str, List[int]]:
        """Create index mapping keywords to question numbers"""
        index = {}
        
        for question in questions:
            question_num = question.get('number', 0)
            text = question.get('text', '') + ' ' + ' '.join(question.get('topics', []))
            
            keywords, _ = zip(*self.extract_keywords(text, max_keywords=5)) if self.keywords else ([], )
            
            for keyword in keywords:
                if keyword not in index:
                    index[keyword] = []
                index[keyword].append(question_num)
        
        return index
