"""
기본 TTS 어댑터 인터페이스
모든 TTS 모델 어댑터가 구현해야 하는 추상 클래스
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
import os


class BaseTTSAdapter(ABC):
    """TTS 모델 어댑터 기본 클래스"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        어댑터 초기화
        
        Args:
            config: 모델별 설정 딕셔너리
        """
        self.config = config
        self.model = None
        self.is_loaded = False
    
    @abstractmethod
    def load_model(self) -> bool:
        """
        모델을 로드합니다.
        
        Returns:
            bool: 로드 성공 여부
        """
        pass
    
    @abstractmethod
    def generate_speech(self, text: str, output_path: str) -> bool:
        """
        텍스트를 음성으로 변환합니다.
        
        Args:
            text: 변환할 텍스트
            output_path: 출력 파일 경로
            
        Returns:
            bool: 변환 성공 여부
        """
        pass
    
    @abstractmethod
    def unload_model(self) -> None:
        """모델을 메모리에서 해제합니다."""
        pass
    
    def is_model_loaded(self) -> bool:
        """
        모델 로드 상태를 확인합니다.
        
        Returns:
            bool: 모델 로드 여부
        """
        return self.is_loaded
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        모델 정보를 반환합니다.
        
        Returns:
            Dict[str, Any]: 모델 정보 딕셔너리
        """
        return {
            "model_name": self.__class__.__name__,
            "config": self.config,
            "is_loaded": self.is_loaded
        }
    
    def _ensure_output_dir(self, output_path: str) -> None:
        """출력 디렉토리가 존재하는지 확인하고 없으면 생성합니다."""
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)
