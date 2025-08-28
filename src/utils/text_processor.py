"""
텍스트 처리 유틸리티
다양한 텍스트 포맷 지원 및 전처리 기능
"""

import os
import re
import logging
from typing import List, Optional, Dict, Any
from pathlib import Path
import chardet


class TextProcessor:
    """텍스트 처리 클래스"""
    
    def __init__(self):
        """텍스트 프로세서 초기화"""
        self.logger = logging.getLogger(__name__)
        
        # 지원되는 파일 확장자
        self.supported_extensions = {'.txt', '.md', '.rst', '.csv'}
        
        # 한국어 텍스트 정규화 규칙
        self.korean_normalization_rules = {
            # 숫자 읽기 규칙
            r'\d+': self._number_to_korean,
            # 영어 약어 처리
            r'\b[A-Z]{2,}\b': self._abbreviation_to_korean,
            # 특수문자 처리
            r'[^\w\s가-힣.,!?]': '',
            # 연속된 공백 제거
            r'\s+': ' '
        }
    
    def read_text_file(self, file_path: str) -> Optional[str]:
        """
        텍스트 파일을 읽어 내용을 반환합니다.
        
        Args:
            file_path: 읽을 텍스트 파일 경로
            
        Returns:
            Optional[str]: 파일 내용 또는 None (실패시)
        """
        try:
            file_path = Path(file_path)
            
            # 파일 존재 확인
            if not file_path.exists():
                self.logger.error(f"File not found: {file_path}")
                return None
            
            # 확장자 확인
            if file_path.suffix.lower() not in self.supported_extensions:
                self.logger.warning(f"Unsupported file extension: {file_path.suffix}")
            
            # 인코딩 감지
            encoding = self._detect_encoding(file_path)
            
            # 파일 읽기
            with open(file_path, 'r', encoding=encoding) as f:
                content = f.read()
            
            self.logger.info(f"Successfully read file: {file_path} (encoding: {encoding})")
            return content
            
        except Exception as e:
            self.logger.error(f"Error reading file {file_path}: {str(e)}")
            return None
    
    def read_text_from_directory(self, directory_path: str) -> Dict[str, str]:
        """
        디렉토리 내의 모든 텍스트 파일을 읽습니다.
        
        Args:
            directory_path: 읽을 디렉토리 경로
            
        Returns:
            Dict[str, str]: 파일명: 내용 딕셔너리
        """
        results = {}
        try:
            directory = Path(directory_path)
            
            if not directory.exists() or not directory.is_dir():
                self.logger.error(f"Directory not found or not a directory: {directory}")
                return results
            
            # 지원되는 파일들 찾기
            for file_path in directory.rglob('*'):
                if file_path.is_file() and file_path.suffix.lower() in self.supported_extensions:
                    content = self.read_text_file(str(file_path))
                    if content:
                        relative_path = str(file_path.relative_to(directory))
                        results[relative_path] = content
            
            self.logger.info(f"Read {len(results)} files from directory: {directory}")
            return results
            
        except Exception as e:
            self.logger.error(f"Error reading directory {directory_path}: {str(e)}")
            return results
    
    def preprocess_text(self, text: str, normalize_korean: bool = True, 
                       remove_urls: bool = True, remove_emails: bool = True) -> str:
        """
        텍스트를 전처리합니다.
        
        Args:
            text: 전처리할 텍스트
            normalize_korean: 한국어 정규화 적용 여부
            remove_urls: URL 제거 여부
            remove_emails: 이메일 주소 제거 여부
            
        Returns:
            str: 전처리된 텍스트
        """
        try:
            # 기본 정리
            processed_text = text.strip()
            
            # URL 제거
            if remove_urls:
                processed_text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', processed_text)
            
            # 이메일 제거
            if remove_emails:
                processed_text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '', processed_text)
            
            # 한국어 정규화
            if normalize_korean:
                processed_text = self._normalize_korean_text(processed_text)
            
            # 연속된 공백 제거
            processed_text = re.sub(r'\s+', ' ', processed_text)
            
            # 앞뒤 공백 제거
            processed_text = processed_text.strip()
            
            return processed_text
            
        except Exception as e:
            self.logger.error(f"Error preprocessing text: {str(e)}")
            return text
    
    def split_text_by_sentences(self, text: str, max_length: int = 500) -> List[str]:
        """
        텍스트를 문장 단위로 분할합니다.
        
        Args:
            text: 분할할 텍스트
            max_length: 최대 문장 길이
            
        Returns:
            List[str]: 분할된 문장 목록
        """
        try:
            # 한국어 문장 분할 패턴
            sentence_patterns = [
                r'[.!?]\s+',  # 마침표, 느낌표, 물음표 뒤 공백
                r'[。]\s*',   # 한국어 마침표
                r'\n{2,}',    # 두 개 이상의 줄바꿈
            ]
            
            sentences = [text]
            
            # 패턴별로 분할
            for pattern in sentence_patterns:
                new_sentences = []
                for sentence in sentences:
                    new_sentences.extend(re.split(pattern, sentence))
                sentences = new_sentences
            
            # 빈 문장 제거 및 길이 조정
            result = []
            for sentence in sentences:
                sentence = sentence.strip()
                if sentence:
                    if len(sentence) <= max_length:
                        result.append(sentence)
                    else:
                        # 긴 문장은 더 작게 분할
                        result.extend(self._split_long_sentence(sentence, max_length))
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error splitting text: {str(e)}")
            return [text]
    
    def extract_metadata(self, text: str) -> Dict[str, Any]:
        """
        텍스트에서 메타데이터를 추출합니다.
        
        Args:
            text: 분석할 텍스트
            
        Returns:
            Dict[str, Any]: 추출된 메타데이터
        """
        try:
            metadata = {
                'character_count': len(text),
                'word_count': len(text.split()),
                'line_count': len(text.splitlines()),
                'korean_ratio': self._calculate_korean_ratio(text),
                'has_urls': bool(re.search(r'http[s]?://', text)),
                'has_emails': bool(re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)),
                'estimated_speech_duration': self._estimate_speech_duration(text)
            }
            
            return metadata
            
        except Exception as e:
            self.logger.error(f"Error extracting metadata: {str(e)}")
            return {}
    
    def _detect_encoding(self, file_path: Path) -> str:
        """파일의 인코딩을 감지합니다."""
        try:
            with open(file_path, 'rb') as f:
                raw_data = f.read()
            
            result = chardet.detect(raw_data)
            encoding = result['encoding']
            
            # UTF-8을 우선적으로 시도
            if encoding.lower() in ['utf-8', 'utf-8-sig']:
                return 'utf-8'
            elif encoding.lower() in ['euc-kr', 'cp949']:
                return 'cp949'
            else:
                return encoding or 'utf-8'
                
        except Exception as e:
            self.logger.warning(f"Encoding detection failed for {file_path}: {str(e)}")
            return 'utf-8'
    
    def _normalize_korean_text(self, text: str) -> str:
        """한국어 텍스트를 정규화합니다."""
        try:
            # 숫자를 한국어로 변환
            text = re.sub(r'\d+', lambda m: self._number_to_korean(m.group()), text)
            
            # 영어 약어 처리
            text = re.sub(r'\b[A-Z]{2,}\b', lambda m: self._abbreviation_to_korean(m.group()), text)
            
            # 특수문자 정리
            text = re.sub(r'[^\w\s가-힣.,!?]', '', text)
            
            return text
            
        except Exception as e:
            self.logger.error(f"Error normalizing Korean text: {str(e)}")
            return text
    
    def _number_to_korean(self, number_str: str) -> str:
        """숫자를 한국어로 변환합니다."""
        try:
            number = int(number_str)
            
            # 간단한 숫자 변환 (실제로는 더 복잡한 변환 필요)
            if number == 0:
                return "영"
            elif number == 1:
                return "일"
            elif number == 2:
                return "이"
            elif number == 3:
                return "삼"
            elif number == 4:
                return "사"
            elif number == 5:
                return "오"
            else:
                return number_str  # 복잡한 숫자는 원래대로
                
        except ValueError:
            return number_str
    
    def _abbreviation_to_korean(self, abbr: str) -> str:
        """영어 약어를 한국어로 변환합니다."""
        abbreviation_map = {
            'AI': '에이아이',
            'TTS': '티티에스',
            'API': '에이피아이',
            'URL': '유알엘',
            'CPU': '씨피유',
            'GPU': '지피유',
            'USB': '유에스비'
        }
        
        return abbreviation_map.get(abbr, abbr)
    
    def _split_long_sentence(self, sentence: str, max_length: int) -> List[str]:
        """긴 문장을 더 작은 단위로 분할합니다."""
        if len(sentence) <= max_length:
            return [sentence]
        
        # 쉼표나 접속사 기준으로 분할
        parts = re.split(r'[,、]', sentence)
        
        result = []
        current_part = ""
        
        for part in parts:
            part = part.strip()
            if len(current_part + part) <= max_length:
                current_part = (current_part + " " + part).strip()
            else:
                if current_part:
                    result.append(current_part)
                current_part = part
        
        if current_part:
            result.append(current_part)
        
        return result
    
    def _calculate_korean_ratio(self, text: str) -> float:
        """텍스트에서 한국어 비율을 계산합니다."""
        korean_chars = len(re.findall(r'[가-힣]', text))
        total_chars = len(re.findall(r'[가-힣a-zA-Z]', text))
        
        return korean_chars / total_chars if total_chars > 0 else 0.0
    
    def _estimate_speech_duration(self, text: str) -> float:
        """음성 생성 예상 시간을 계산합니다 (초 단위)."""
        # 평균적으로 한국어는 분당 300-400자 정도
        chars_per_second = 6.0  # 초당 약 6자
        return len(text) / chars_per_second
