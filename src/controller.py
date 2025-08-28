"""
통합 TTS 컨트롤러
모든 TTS 모델을 통합 관리하는 메인 컨트롤러 클래스
"""

import logging
from typing import Dict, Any, Optional, List
from pathlib import Path

# 어댑터 import
from .adapters.coqui_adapter import CoquiTTSAdapter
from .adapters.bark_adapter import BarkTTSAdapter
from .adapters.vits_adapter import VITSAdapter
from .adapters.styletts2_adapter import StyleTTS2Adapter
from .adapters.tortoise_adapter import TortoiseTTSAdapter
from .adapters.base_adapter import BaseTTSAdapter

# 설정 import
import config


class UnifiedTTSController:
    """통합 TTS 컨트롤러 클래스"""
    
    def __init__(self):
        """컨트롤러 초기화"""
        self.logger = logging.getLogger(__name__)
        
        # 어댑터 매핑
        self.adapter_classes = {
            "coqui": CoquiTTSAdapter,
            "bark": BarkTTSAdapter,
            "vits": VITSAdapter,
            "styletts2": StyleTTS2Adapter,
            "tortoise": TortoiseTTSAdapter
        }
        
        # 현재 로드된 어댑터들
        self.loaded_adapters: Dict[str, BaseTTSAdapter] = {}
        
        # 현재 활성 모델
        self.current_model: Optional[str] = None
        
        self.logger.info("UnifiedTTSController initialized")
    
    def get_supported_models(self) -> List[str]:
        """
        지원되는 TTS 모델 목록을 반환합니다.
        
        Returns:
            List[str]: 지원되는 모델 이름 목록
        """
        return config.SUPPORTED_MODELS
    
    def load_model(self, model_name: str) -> bool:
        """
        지정된 TTS 모델을 로드합니다.
        
        Args:
            model_name: 로드할 모델 이름
            
        Returns:
            bool: 로드 성공 여부
        """
        if model_name not in config.SUPPORTED_MODELS:
            self.logger.error(f"Unsupported model: {model_name}")
            return False
        
        # 이미 로드된 경우 바로 활성화
        if model_name in self.loaded_adapters:
            self.current_model = model_name
            self.logger.info(f"Model {model_name} already loaded, activated")
            return True
        
        try:
            # 모델 설정 가져오기
            model_config = config.MODEL_CONFIGS.get(model_name, {})
            
            # 어댑터 생성
            adapter_class = self.adapter_classes[model_name]
            adapter = adapter_class(model_config)
            
            # 모델 로드
            if adapter.load_model():
                self.loaded_adapters[model_name] = adapter
                self.current_model = model_name
                self.logger.info(f"Model {model_name} loaded and activated successfully")
                return True
            else:
                self.logger.error(f"Failed to load model {model_name}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error loading model {model_name}: {str(e)}")
            return False
    
    def unload_model(self, model_name: str) -> bool:
        """
        지정된 TTS 모델을 언로드합니다.
        
        Args:
            model_name: 언로드할 모델 이름
            
        Returns:
            bool: 언로드 성공 여부
        """
        if model_name not in self.loaded_adapters:
            self.logger.warning(f"Model {model_name} is not loaded")
            return False
        
        try:
            # 모델 언로드
            self.loaded_adapters[model_name].unload_model()
            del self.loaded_adapters[model_name]
            
            # 현재 활성 모델이었다면 초기화
            if self.current_model == model_name:
                self.current_model = None
            
            self.logger.info(f"Model {model_name} unloaded successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error unloading model {model_name}: {str(e)}")
            return False
    
    def switch_model(self, model_name: str) -> bool:
        """
        활성 모델을 변경합니다.
        
        Args:
            model_name: 활성화할 모델 이름
            
        Returns:
            bool: 변경 성공 여부
        """
        if model_name not in config.SUPPORTED_MODELS:
            self.logger.error(f"Unsupported model: {model_name}")
            return False
        
        # 모델이 로드되어 있지 않다면 로드
        if model_name not in self.loaded_adapters:
            if not self.load_model(model_name):
                return False
        
        self.current_model = model_name
        self.logger.info(f"Switched to model: {model_name}")
        return True
    
    def generate_speech(self, text: str, output_path: str, model_name: Optional[str] = None) -> bool:
        """
        텍스트를 음성으로 변환합니다.
        
        Args:
            text: 변환할 텍스트
            output_path: 출력 파일 경로
            model_name: 사용할 모델 (None시 현재 활성 모델 사용)
            
        Returns:
            bool: 변환 성공 여부
        """
        # 모델 결정
        target_model = model_name if model_name else self.current_model
        
        if not target_model:
            self.logger.error("No model specified and no active model")
            return False
        
        # 모델이 로드되어 있는지 확인
        if target_model not in self.loaded_adapters:
            self.logger.info(f"Model {target_model} not loaded, loading now...")
            if not self.load_model(target_model):
                return False
        
        try:
            # 음성 생성
            adapter = self.loaded_adapters[target_model]
            success = adapter.generate_speech(text, output_path)
            
            if success:
                self.logger.info(f"Speech generated successfully using {target_model}")
            else:
                self.logger.error(f"Failed to generate speech using {target_model}")
            
            return success
            
        except Exception as e:
            self.logger.error(f"Error generating speech: {str(e)}")
            return False
    
    def generate_speech_all_models(self, text: str, output_dir: str, filename_prefix: str = "output") -> Dict[str, bool]:
        """
        모든 지원되는 모델로 음성을 생성합니다.
        
        Args:
            text: 변환할 텍스트
            output_dir: 출력 디렉토리
            filename_prefix: 파일명 접두사
            
        Returns:
            Dict[str, bool]: 모델별 생성 성공 여부
        """
        results = {}
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        for model_name in config.SUPPORTED_MODELS:
            try:
                output_file = output_path / f"{filename_prefix}_{model_name}.{config.DEFAULT_OUTPUT_FORMAT}"
                success = self.generate_speech(text, str(output_file), model_name)
                results[model_name] = success
                
                if success:
                    self.logger.info(f"Generated speech with {model_name}: {output_file}")
                else:
                    self.logger.error(f"Failed to generate speech with {model_name}")
                    
            except Exception as e:
                self.logger.error(f"Error with model {model_name}: {str(e)}")
                results[model_name] = False
        
        return results
    
    def get_current_model(self) -> Optional[str]:
        """
        현재 활성 모델을 반환합니다.
        
        Returns:
            Optional[str]: 현재 활성 모델 이름
        """
        return self.current_model
    
    def get_loaded_models(self) -> List[str]:
        """
        현재 로드된 모델 목록을 반환합니다.
        
        Returns:
            List[str]: 로드된 모델 이름 목록
        """
        return list(self.loaded_adapters.keys())
    
    def get_model_info(self, model_name: str) -> Optional[Dict[str, Any]]:
        """
        모델 정보를 반환합니다.
        
        Args:
            model_name: 정보를 요청할 모델 이름
            
        Returns:
            Optional[Dict[str, Any]]: 모델 정보 또는 None
        """
        if model_name not in self.loaded_adapters:
            return None
        
        return self.loaded_adapters[model_name].get_model_info()
    
    def get_all_models_info(self) -> Dict[str, Any]:
        """
        모든 로드된 모델의 정보를 반환합니다.
        
        Returns:
            Dict[str, Any]: 모델별 정보 딕셔너리
        """
        info = {}
        for model_name in self.loaded_adapters:
            info[model_name] = self.get_model_info(model_name)
        
        return info
    
    def cleanup(self) -> None:
        """모든 리소스를 정리합니다."""
        self.logger.info("Cleaning up all models...")
        
        for model_name in list(self.loaded_adapters.keys()):
            self.unload_model(model_name)
        
        self.current_model = None
        self.logger.info("Cleanup completed")
    
    def __enter__(self):
        """컨텍스트 매니저 진입"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """컨텍스트 매니저 종료"""
        self.cleanup()
