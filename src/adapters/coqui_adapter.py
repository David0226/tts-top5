"""
Coqui TTS 어댑터
Coqui TTS 모델을 통일된 인터페이스로 래핑
"""

import os
import logging
from typing import Dict, Any, Optional

from .base_adapter import BaseTTSAdapter

try:
    from TTS.api import TTS
    COQUI_AVAILABLE = True
except ImportError:
    COQUI_AVAILABLE = False


class CoquiTTSAdapter(BaseTTSAdapter):
    """Coqui TTS 어댑터 클래스"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Coqui TTS 어댑터 초기화
        
        Args:
            config: Coqui TTS 설정
        """
        super().__init__(config)
        self.logger = logging.getLogger(__name__)
        
        if not COQUI_AVAILABLE:
            raise ImportError("Coqui TTS not installed. Please install with: pip install TTS")
    
    def load_model(self) -> bool:
        """
        Coqui TTS 모델을 로드합니다.
        
        Returns:
            bool: 로드 성공 여부
        """
        try:
            self.logger.info(f"Loading Coqui TTS model: {self.config['model_name']}")
            
            # GPU 사용 가능 여부 확인
            device = "cuda" if self._is_gpu_available() else "cpu"
            
            # 모델 로드
            self.model = TTS(
                model_name=self.config["model_name"],
                progress_bar=False,
                gpu=device == "cuda"
            )
            
            self.is_loaded = True
            self.logger.info(f"Coqui TTS model loaded successfully on {device}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to load Coqui TTS model: {str(e)}")
            self.is_loaded = False
            return False
    
    def generate_speech(self, text: str, output_path: str) -> bool:
        """
        텍스트를 음성으로 변환합니다.
        
        Args:
            text: 변환할 텍스트
            output_path: 출력 파일 경로
            
        Returns:
            bool: 변환 성공 여부
        """
        if not self.is_loaded:
            self.logger.error("Model not loaded. Call load_model() first.")
            return False
        
        try:
            self.logger.info(f"Generating speech for text: {text[:50]}...")
            
            # 출력 디렉토리 확인
            self._ensure_output_dir(output_path)
            
            # 음성 생성
            self.model.tts_to_file(
                text=text,
                file_path=output_path,
                speaker_wav=None,  # 기본 화자 사용
                language="ko",     # 한국어 설정
                speed=self.config.get("speed", 1.0)
            )
            
            self.logger.info(f"Speech generated successfully: {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to generate speech: {str(e)}")
            return False
    
    def unload_model(self) -> None:
        """모델을 메모리에서 해제합니다."""
        if self.model is not None:
            del self.model
            self.model = None
            self.is_loaded = False
            self.logger.info("Coqui TTS model unloaded")
    
    def _is_gpu_available(self) -> bool:
        """GPU 사용 가능 여부를 확인합니다."""
        try:
            import torch
            return torch.cuda.is_available()
        except ImportError:
            return False
    
    def get_supported_languages(self) -> list:
        """지원되는 언어 목록을 반환합니다."""
        return ["ko", "en", "es", "fr", "de", "it", "pt", "pl", "tr", "ru", "nl", "cs", "ar", "zh-cn", "ja"]
    
    def get_model_info(self) -> Dict[str, Any]:
        """모델 정보를 반환합니다."""
        info = super().get_model_info()
        info.update({
            "model_type": "Coqui TTS",
            "supported_languages": self.get_supported_languages(),
            "gpu_available": self._is_gpu_available()
        })
        return info
