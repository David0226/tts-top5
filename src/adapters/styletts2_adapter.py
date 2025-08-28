"""
StyleTTS2 어댑터
StyleTTS2 모델을 통일된 인터페이스로 래핑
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


class StyleTTS2Adapter(BaseTTSAdapter):
    """StyleTTS2 어댑터 클래스"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        StyleTTS2 어댑터 초기화
        
        Args:
            config: StyleTTS2 설정
        """
        super().__init__(config)
        self.logger = logging.getLogger(__name__)
        
        if not AUDIO_LIBS_AVAILABLE:
            raise ImportError("Audio libraries not installed. Please install with: pip install librosa soundfile")
        
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.sample_rate = 24000
        
        # 스타일 매핑
        self.style_presets = {
            "neutral": {"weight": 1.0, "emotion": 0.0, "energy": 0.5},
            "happy": {"weight": 1.2, "emotion": 0.8, "energy": 0.8},
            "sad": {"weight": 0.8, "emotion": -0.6, "energy": 0.3},
            "excited": {"weight": 1.5, "emotion": 0.9, "energy": 0.9},
            "calm": {"weight": 0.9, "emotion": 0.2, "energy": 0.2}
        }
    
    def load_model(self) -> bool:
        """
        StyleTTS2 모델을 로드합니다.
        
        Returns:
            bool: 로드 성공 여부
        """
        try:
            self.logger.info("Loading StyleTTS2 model...")
            
            # StyleTTS2 모델 로드 시뮬레이션
            # 실제 구현에서는 사전 훈련된 StyleTTS2 모델을 로드해야 함
            self.logger.warning("StyleTTS2 model loading is simulated. Implement actual model loading.")
            
            # 임시로 더미 모델 생성
            self.model = self._create_dummy_model()
            
            self.is_loaded = True
            self.logger.info(f"StyleTTS2 model loaded successfully on {self.device}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to load StyleTTS2 model: {str(e)}")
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
            processed_text = self._preprocess_text(text)
            
            # 스타일 설정
            style_config = self._get_style_config()
            
            # 음성 생성 (시뮬레이션)
            audio = self._generate_stylized_audio(processed_text, style_config)
            
            # 속도 조정
            speed = self.config.get("speed", 1.0)
            if speed != 1.0:
                audio = librosa.effects.time_stretch(audio, rate=speed)
            
            # 노이즈 레벨 적용
            noise_level = self.config.get("noise_level", 0.02)
            if noise_level > 0:
                audio = self._apply_noise(audio, noise_level)
            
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
            self.logger.info("StyleTTS2 model unloaded")
    
    def _create_dummy_model(self):
        """더미 모델을 생성합니다 (실제 구현시 제거)."""
        return {"dummy": "styletts2_model"}
    
    def _preprocess_text(self, text: str) -> str:
        """텍스트를 전처리합니다."""
        # 기본적인 텍스트 정리
        text = text.strip()
        
        # 문장 끝 정규화
        if not text.endswith(('.', '!', '?')):
            text += '.'
        
        return text
    
    def _get_style_config(self) -> Dict[str, float]:
        """스타일 설정을 가져옵니다."""
        weight = self.config.get("weight", 1.0)
        
        # 사전 정의된 스타일이나 커스텀 설정 사용
        style_name = self.config.get("style", "neutral")
        if style_name in self.style_presets:
            style_config = self.style_presets[style_name].copy()
            style_config["weight"] *= weight
        else:
            style_config = {
                "weight": weight,
                "emotion": 0.0,
                "energy": 0.5
            }
        
        return style_config
    
    def _generate_stylized_audio(self, text: str, style_config: Dict[str, float]) -> np.ndarray:
        """스타일이 적용된 음성을 생성합니다 (시뮬레이션)."""
        # 텍스트 길이에 비례한 더미 오디오 생성
        duration = len(text) * 0.12  # 글자당 0.12초 (StyleTTS2는 더 자연스러움)
        samples = int(duration * self.sample_rate)
        
        # 기본 주파수 및 스타일 적용
        base_freq = 200
        emotion_factor = style_config.get("emotion", 0.0)
        energy_factor = style_config.get("energy", 0.5)
        weight = style_config.get("weight", 1.0)
        
        # 주파수 조정 (감정에 따라)
        freq = base_freq * (1 + emotion_factor * 0.3)
        
        # 오디오 생성
        t = np.linspace(0, duration, samples)
        
        # 복합 파형 생성 (더 자연스러운 소리를 위해)
        audio = np.zeros_like(t)
        for harmonic in range(1, 6):
            amplitude = weight * energy_factor / harmonic
            audio += amplitude * np.sin(2 * np.pi * freq * harmonic * t)
        
        # 자연스러운 엔벨로프 적용
        attack = int(0.1 * self.sample_rate)  # 0.1초 attack
        decay = int(0.1 * self.sample_rate)   # 0.1초 decay
        
        envelope = np.ones_like(audio)
        if len(envelope) > attack:
            envelope[:attack] = np.linspace(0, 1, attack)
        if len(envelope) > decay:
            envelope[-decay:] = np.linspace(1, 0, decay)
        
        audio = audio * envelope * 0.3  # 볼륨 조정
        
        return audio.astype(np.float32)
    
    def _apply_noise(self, audio: np.ndarray, noise_level: float) -> np.ndarray:
        """노이즈를 적용합니다."""
        noise = np.random.normal(0, noise_level, audio.shape)
        return audio + noise
    
    def get_available_styles(self) -> list:
        """사용 가능한 스타일 목록을 반환합니다."""
        return list(self.style_presets.keys())
    
    def set_custom_style(self, style_name: str, config: Dict[str, float]) -> None:
        """커스텀 스타일을 설정합니다."""
        self.style_presets[style_name] = config
        self.logger.info(f"Custom style '{style_name}' added")
    
    def get_supported_features(self) -> Dict[str, Any]:
        """지원되는 기능들을 반환합니다."""
        return {
            "style_control": True,
            "emotion_control": True,
            "speed_control": True,
            "weight_control": True,
            "noise_control": True,
            "real_time": False,
            "voice_cloning": True
        }
    
    def get_model_info(self) -> Dict[str, Any]:
        """모델 정보를 반환합니다."""
        info = super().get_model_info()
        info.update({
            "model_type": "StyleTTS2",
            "device": self.device,
            "sample_rate": self.sample_rate,
            "supported_features": self.get_supported_features(),
            "available_styles": self.get_available_styles(),
            "language": "Korean"
        })
        return info
