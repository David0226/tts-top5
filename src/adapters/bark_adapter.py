"""
Bark AI 어댑터
Bark AI 모델을 통일된 인터페이스로 래핑
"""

import os
import logging
import numpy as np
from typing import Dict, Any, Optional

from .base_adapter import BaseTTSAdapter

try:
    from bark import SAMPLE_RATE, generate_audio, preload_models
    from bark.generation import SUPPORTED_LANGS
    import scipy.io.wavfile as wavfile
    BARK_AVAILABLE = True
except ImportError:
    BARK_AVAILABLE = False


class BarkTTSAdapter(BaseTTSAdapter):
    """Bark AI TTS 어댑터 클래스"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Bark TTS 어댑터 초기화
        
        Args:
            config: Bark TTS 설정
        """
        super().__init__(config)
        self.logger = logging.getLogger(__name__)
        
        if not BARK_AVAILABLE:
            raise ImportError("Bark not installed. Please install with: pip install bark-voice-cloning")
        
        # Bark 설정 매핑
        self.speed_mapping = {
            "slow": 0.8,
            "normal": 1.0,
            "fast": 1.2
        }
    
    def load_model(self) -> bool:
        """
        Bark AI 모델을 로드합니다.
        
        Returns:
            bool: 로드 성공 여부
        """
        try:
            self.logger.info("Loading Bark AI models...")
            
            # Bark 모델들을 사전 로드
            preload_models()
            
            self.is_loaded = True
            self.logger.info("Bark AI models loaded successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to load Bark AI models: {str(e)}")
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
            
            # 화자 및 감정 설정
            speaker = self.config.get("speaker", "v2/ko_speaker_1")
            emotion = self.config.get("emotion", "neutral")
            
            # 텍스트에 화자 정보 추가
            if emotion != "neutral":
                text_prompt = f"[{emotion}] {text}"
            else:
                text_prompt = text
            
            # 음성 생성
            audio_array = generate_audio(
                text_prompt,
                history_prompt=speaker,
                text_temp=0.7,
                waveform_temp=0.7
            )
            
            # 속도 조정
            speed = self.config.get("speed", "normal")
            speed_factor = self.speed_mapping.get(speed, 1.0)
            
            if speed_factor != 1.0:
                audio_array = self._adjust_speed(audio_array, speed_factor)
            
            # 노이즈 추가 (선택사항)
            noise_level = self.config.get("noise_level", 0.01)
            if noise_level > 0:
                audio_array = self._add_noise(audio_array, noise_level)
            
            # WAV 파일로 저장
            wavfile.write(output_path, SAMPLE_RATE, audio_array)
            
            self.logger.info(f"Speech generated successfully: {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to generate speech: {str(e)}")
            return False
    
    def unload_model(self) -> None:
        """모델을 메모리에서 해제합니다."""
        # Bark는 자동으로 관리되므로 특별한 해제 과정이 필요하지 않음
        self.is_loaded = False
        self.logger.info("Bark AI models unloaded")
    
    def _adjust_speed(self, audio_array: np.ndarray, speed_factor: float) -> np.ndarray:
        """오디오 속도를 조정합니다."""
        try:
            import librosa
            return librosa.effects.time_stretch(audio_array, rate=speed_factor)
        except ImportError:
            self.logger.warning("librosa not available, speed adjustment skipped")
            return audio_array
    
    def _add_noise(self, audio_array: np.ndarray, noise_level: float) -> np.ndarray:
        """오디오에 배경 노이즈를 추가합니다."""
        noise = np.random.normal(0, noise_level, audio_array.shape)
        return audio_array + noise
    
    def get_supported_languages(self) -> list:
        """지원되는 언어 목록을 반환합니다."""
        return list(SUPPORTED_LANGS) if BARK_AVAILABLE else []
    
    def get_supported_speakers(self) -> list:
        """지원되는 화자 목록을 반환합니다."""
        return [
            "v2/ko_speaker_0",
            "v2/ko_speaker_1", 
            "v2/ko_speaker_2",
            "v2/ko_speaker_3",
            "v2/ko_speaker_4",
            "v2/ko_speaker_5",
            "v2/ko_speaker_6",
            "v2/ko_speaker_7",
            "v2/ko_speaker_8",
            "v2/ko_speaker_9"
        ]
    
    def get_supported_emotions(self) -> list:
        """지원되는 감정 목록을 반환합니다."""
        return ["neutral", "happy", "sad", "angry", "surprised", "fearful", "disgusted"]
    
    def get_model_info(self) -> Dict[str, Any]:
        """모델 정보를 반환합니다."""
        info = super().get_model_info()
        info.update({
            "model_type": "Bark AI",
            "supported_languages": self.get_supported_languages(),
            "supported_speakers": self.get_supported_speakers(),
            "supported_emotions": self.get_supported_emotions(),
            "sample_rate": SAMPLE_RATE if BARK_AVAILABLE else None
        })
        return info
