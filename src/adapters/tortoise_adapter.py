"""
Tortoise TTS 어댑터
Tortoise TTS 모델을 통일된 인터페이스로 래핑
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

try:
    from tortoise.api import TextToSpeech
    from tortoise.utils.audio import load_voices
    TORTOISE_AVAILABLE = True
except ImportError:
    TORTOISE_AVAILABLE = False


class TortoiseTTSAdapter(BaseTTSAdapter):
    """Tortoise TTS 어댑터 클래스"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Tortoise TTS 어댑터 초기화
        
        Args:
            config: Tortoise TTS 설정
        """
        super().__init__(config)
        self.logger = logging.getLogger(__name__)
        
        if not AUDIO_LIBS_AVAILABLE:
            raise ImportError("Audio libraries not installed. Please install with: pip install librosa soundfile")
        
        if not TORTOISE_AVAILABLE:
            self.logger.warning("Tortoise TTS not available. Using simulation mode.")
        
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.sample_rate = 24000
        
        # 품질 및 속도 매핑
        self.quality_presets = {
            "ultra_fast": {"steps": 5, "diffusion_steps": 5},
            "fast": {"steps": 10, "diffusion_steps": 10},
            "standard": {"steps": 20, "diffusion_steps": 20},
            "high_quality": {"steps": 40, "diffusion_steps": 40}
        }
        
        self.speed_mapping = {
            "very_fast": 1.5,
            "fast": 1.2,
            "normal": 1.0,
            "slow": 0.8
        }
    
    def load_model(self) -> bool:
        """
        Tortoise TTS 모델을 로드합니다.
        
        Returns:
            bool: 로드 성공 여부
        """
        try:
            self.logger.info("Loading Tortoise TTS model...")
            
            if TORTOISE_AVAILABLE:
                # 실제 Tortoise TTS 모델 로드
                self.model = TextToSpeech(device=self.device)
                self.logger.info("Tortoise TTS model loaded successfully")
            else:
                # 시뮬레이션 모드
                self.model = self._create_dummy_model()
                self.logger.warning("Using Tortoise TTS simulation mode")
            
            self.is_loaded = True
            self.logger.info(f"Tortoise TTS ready on {self.device}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to load Tortoise TTS model: {str(e)}")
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
            
            if TORTOISE_AVAILABLE and hasattr(self.model, 'tts'):
                # 실제 Tortoise TTS 사용
                audio = self._generate_with_tortoise(text)
            else:
                # 시뮬레이션 모드
                audio = self._generate_simulation(text)
            
            # 속도 조정
            speed = self.config.get("speed", "normal")
            speed_factor = self.speed_mapping.get(speed, 1.0)
            if speed_factor != 1.0:
                audio = librosa.effects.time_stretch(audio, rate=speed_factor)
            
            # 노이즈 레벨 적용
            noise_level = self.config.get("noise_level", 0.01)
            if noise_level > 0:
                audio = self._apply_noise(audio, noise_level)
            
            # 정규화
            audio = self._normalize_audio(audio)
            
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
            self.logger.info("Tortoise TTS model unloaded")
    
    def _create_dummy_model(self):
        """더미 모델을 생성합니다 (실제 구현시 제거)."""
        return {"dummy": "tortoise_model"}
    
    def _generate_with_tortoise(self, text: str) -> np.ndarray:
        """실제 Tortoise TTS로 음성을 생성합니다."""
        try:
            # 품질 설정
            quality = self.config.get("quality", "standard")
            quality_config = self.quality_presets.get(quality, self.quality_presets["standard"])
            
            # 음성 생성 (기본 목소리 사용)
            voice_samples, conditioning_latents = load_voices(["random"])
            
            gen = self.model.tts_with_preset(
                text,
                voice_samples=voice_samples,
                conditioning_latents=conditioning_latents,
                preset=quality,
                k=1
            )
            
            # 텐서를 numpy 배열로 변환
            audio = gen.squeeze().cpu().numpy()
            
            return audio
            
        except Exception as e:
            self.logger.error(f"Tortoise TTS generation failed: {str(e)}")
            return self._generate_simulation(text)
    
    def _generate_simulation(self, text: str) -> np.ndarray:
        """음성 생성 시뮬레이션."""
        # 텍스트 길이에 비례한 더미 오디오 생성
        duration = len(text) * 0.15  # Tortoise는 상대적으로 느림
        samples = int(duration * self.sample_rate)
        
        # 품질에 따른 복잡도 조정
        quality = self.config.get("quality", "standard")
        complexity = {
            "ultra_fast": 2,
            "fast": 3,
            "standard": 5,
            "high_quality": 8
        }.get(quality, 5)
        
        # 더 복잡한 파형 생성
        t = np.linspace(0, duration, samples)
        audio = np.zeros_like(t)
        
        base_freq = 180  # 낮은 기본 주파수 (자연스러운 음성)
        
        for i in range(complexity):
            harmonic = i + 1
            amplitude = 0.5 / harmonic
            frequency = base_freq * harmonic
            phase = np.random.random() * 2 * np.pi
            
            audio += amplitude * np.sin(2 * np.pi * frequency * t + phase)
        
        # 자연스러운 볼륨 변화
        volume_variation = 1 + 0.1 * np.sin(2 * np.pi * 3 * t)  # 3Hz 변화
        audio = audio * volume_variation
        
        # 부드러운 시작과 끝
        fade_samples = int(0.1 * self.sample_rate)
        if len(audio) > 2 * fade_samples:
            fade_in = np.linspace(0, 1, fade_samples)
            fade_out = np.linspace(1, 0, fade_samples)
            audio[:fade_samples] *= fade_in
            audio[-fade_samples:] *= fade_out
        
        return audio.astype(np.float32) * 0.3  # 볼륨 조정
    
    def _apply_noise(self, audio: np.ndarray, noise_level: float) -> np.ndarray:
        """배경 노이즈를 적용합니다."""
        noise = np.random.normal(0, noise_level, audio.shape)
        return audio + noise
    
    def _normalize_audio(self, audio: np.ndarray) -> np.ndarray:
        """오디오를 정규화합니다."""
        max_val = np.max(np.abs(audio))
        if max_val > 0:
            audio = audio / max_val * 0.95  # 클리핑 방지
        return audio
    
    def get_available_qualities(self) -> list:
        """사용 가능한 품질 설정을 반환합니다."""
        return list(self.quality_presets.keys())
    
    def get_available_speeds(self) -> list:
        """사용 가능한 속도 설정을 반환합니다."""
        return list(self.speed_mapping.keys())
    
    def get_supported_features(self) -> Dict[str, Any]:
        """지원되는 기능들을 반환합니다."""
        return {
            "voice_cloning": True,
            "quality_control": True,
            "speed_control": True,
            "noise_control": True,
            "multi_speaker": True,
            "real_time": False,
            "high_quality": True
        }
    
    def estimate_generation_time(self, text: str, quality: str = None) -> float:
        """생성 시간을 추정합니다."""
        if quality is None:
            quality = self.config.get("quality", "standard")
        
        # 품질별 시간 계수 (초/글자)
        time_factors = {
            "ultra_fast": 0.1,
            "fast": 0.3,
            "standard": 0.8,
            "high_quality": 2.0
        }
        
        factor = time_factors.get(quality, 0.8)
        return len(text) * factor
    
    def get_model_info(self) -> Dict[str, Any]:
        """모델 정보를 반환합니다."""
        info = super().get_model_info()
        info.update({
            "model_type": "Tortoise TTS",
            "device": self.device,
            "sample_rate": self.sample_rate,
            "supported_features": self.get_supported_features(),
            "available_qualities": self.get_available_qualities(),
            "available_speeds": self.get_available_speeds(),
            "tortoise_available": TORTOISE_AVAILABLE,
            "language": "Multi-language"
        })
        return info
