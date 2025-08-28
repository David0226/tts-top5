"""
VITS 어댑터
VITS 모델을 통일된 인터페이스로 래핑
"""

import os
import logging
import torch
import numpy as np
from typing import Dict, Any, Optional

from .base_adapter import BaseTTSAdapter

try:
    import librosa
    import soundfile as sf
    AUDIO_LIBS_AVAILABLE = True
except ImportError:
    AUDIO_LIBS_AVAILABLE = False


class VITSAdapter(BaseTTSAdapter):
    """VITS TTS 어댑터 클래스"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        VITS 어댑터 초기화
        
        Args:
            config: VITS 설정
        """
        super().__init__(config)
        self.logger = logging.getLogger(__name__)
        
        if not AUDIO_LIBS_AVAILABLE:
            raise ImportError("Audio libraries not installed. Please install with: pip install librosa soundfile")
        
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.sample_rate = 22050
    
    def load_model(self) -> bool:
        """
        VITS 모델을 로드합니다.
        
        Returns:
            bool: 로드 성공 여부
        """
        try:
            self.logger.info("Loading VITS model...")
            
            # VITS 모델 로드 시뮬레이션 (실제 구현에서는 모델 파일 로드)
            # 실제로는 사전 훈련된 VITS 모델을 로드해야 함
            self.logger.warning("VITS model loading is simulated. Implement actual model loading.")
            
            # 임시로 더미 모델 생성
            self.model = self._create_dummy_model()
            
            self.is_loaded = True
            self.logger.info(f"VITS model loaded successfully on {self.device}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to load VITS model: {str(e)}")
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
            
            # 텍스트 전처리
            processed_text = self._preprocess_korean_text(text)
            
            # 음성 생성 (시뮬레이션)
            audio = self._generate_audio_simulation(processed_text)
            
            # 속도 조정
            speed = self.config.get("speed", 1.0)
            if speed != 1.0:
                audio = librosa.effects.time_stretch(audio, rate=speed)
            
            # 노이즈 스케일 적용
            noise_scale = self.config.get("noise_scale", 0.667)
            if noise_scale != 1.0:
                audio = self._apply_noise_scale(audio, noise_scale)
            
            # 길이 스케일 적용
            length_scale = self.config.get("length_scale", 1.0)
            if length_scale != 1.0:
                audio = self._apply_length_scale(audio, length_scale)
            
            # 오디오 파일 저장
            sf.write(output_path, audio, self.sample_rate)
            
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
            self.logger.info("VITS model unloaded")
    
    def _create_dummy_model(self):
        """더미 모델을 생성합니다 (실제 구현시 제거)."""
        return {"dummy": "model"}
    
    def _preprocess_korean_text(self, text: str) -> str:
        """한국어 텍스트를 전처리합니다."""
        # 기본적인 텍스트 정리
        text = text.strip()
        
        # 특수문자 처리
        replacements = {
            "!": "。",
            "?": "。", 
            ".": "。",
            ",": "、",
            ";": "、",
            ":": "、"
        }
        
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        return text
    
    def _generate_audio_simulation(self, text: str) -> np.ndarray:
        """음성 생성 시뮬레이션 (실제 구현시 교체)."""
        # 텍스트 길이에 비례한 더미 오디오 생성
        duration = len(text) * 0.1  # 글자당 0.1초
        samples = int(duration * self.sample_rate)
        
        # 사인파 기반 더미 오디오
        t = np.linspace(0, duration, samples)
        frequency = 220  # A note
        audio = 0.3 * np.sin(2 * np.pi * frequency * t)
        
        # 간단한 엔벨로프 적용
        envelope = np.exp(-t / duration)
        audio = audio * envelope
        
        return audio.astype(np.float32)
    
    def _apply_noise_scale(self, audio: np.ndarray, noise_scale: float) -> np.ndarray:
        """노이즈 스케일을 적용합니다."""
        if noise_scale > 0:
            noise = np.random.normal(0, noise_scale * 0.01, audio.shape)
            audio = audio + noise
        return audio
    
    def _apply_length_scale(self, audio: np.ndarray, length_scale: float) -> np.ndarray:
        """길이 스케일을 적용합니다."""
        if length_scale != 1.0:
            return librosa.effects.time_stretch(audio, rate=1.0/length_scale)
        return audio
    
    def get_supported_features(self) -> Dict[str, Any]:
        """지원되는 기능들을 반환합니다."""
        return {
            "speed_control": True,
            "noise_scale": True,
            "length_scale": True,
            "korean_optimization": True,
            "real_time": False
        }
    
    def get_model_info(self) -> Dict[str, Any]:
        """모델 정보를 반환합니다."""
        info = super().get_model_info()
        info.update({
            "model_type": "VITS",
            "device": self.device,
            "sample_rate": self.sample_rate,
            "supported_features": self.get_supported_features(),
            "language": "Korean (KSS dataset)"
        })
        return info
