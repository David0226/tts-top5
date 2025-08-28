"""
TTS 어댑터 테스트
각 TTS 모델 어댑터의 기능을 테스트합니다.
"""

import unittest
import tempfile
import os
from pathlib import Path
import sys

# 프로젝트 경로 추가
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.adapters.coqui_adapter import CoquiTTSAdapter
from src.adapters.bark_adapter import BarkTTSAdapter
from src.adapters.vits_adapter import VITSAdapter
from src.adapters.styletts2_adapter import StyleTTS2Adapter
from src.adapters.tortoise_adapter import TortoiseTTSAdapter
import config


class TestTTSAdapters(unittest.TestCase):
    """TTS 어댑터 테스트 클래스"""
    
    def setUp(self):
        """테스트 준비"""
        self.test_text = "안녕하세요. 테스트입니다."
        self.temp_dir = tempfile.mkdtemp()
        
    def tearDown(self):
        """테스트 정리"""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_adapter_initialization(self):
        """어댑터 초기화 테스트"""
        for model_name in config.SUPPORTED_MODELS:
            with self.subTest(model=model_name):
                model_config = config.MODEL_CONFIGS.get(model_name, {})
                
                if model_name == "coqui":
                    adapter = CoquiTTSAdapter(model_config)
                elif model_name == "bark":
                    adapter = BarkTTSAdapter(model_config)
                elif model_name == "vits":
                    adapter = VITSAdapter(model_config)
                elif model_name == "styletts2":
                    adapter = StyleTTS2Adapter(model_config)
                elif model_name == "tortoise":
                    adapter = TortoiseTTSAdapter(model_config)
                
                self.assertIsNotNone(adapter)
                self.assertEqual(adapter.config, model_config)
                self.assertFalse(adapter.is_model_loaded())
    
    def test_coqui_adapter(self):
        """Coqui TTS 어댑터 테스트"""
        try:
            config_data = config.MODEL_CONFIGS["coqui"]
            adapter = CoquiTTSAdapter(config_data)
            
            # 모델 정보 확인
            info = adapter.get_model_info()
            self.assertIn("model_type", info)
            self.assertEqual(info["model_type"], "Coqui TTS")
            
            # 지원 언어 확인
            languages = adapter.get_supported_languages()
            self.assertIn("ko", languages)
            
        except ImportError:
            self.skipTest("Coqui TTS not available")
    
    def test_bark_adapter(self):
        """Bark AI 어댑터 테스트"""
        try:
            config_data = config.MODEL_CONFIGS["bark"]
            adapter = BarkTTSAdapter(config_data)
            
            # 모델 정보 확인
            info = adapter.get_model_info()
            self.assertIn("model_type", info)
            self.assertEqual(info["model_type"], "Bark AI")
            
            # 지원 화자 확인
            speakers = adapter.get_supported_speakers()
            self.assertGreater(len(speakers), 0)
            
            # 지원 감정 확인
            emotions = adapter.get_supported_emotions()
            self.assertIn("neutral", emotions)
            
        except ImportError:
            self.skipTest("Bark AI not available")
    
    def test_vits_adapter(self):
        """VITS 어댑터 테스트"""
        config_data = config.MODEL_CONFIGS["vits"]
        adapter = VITSAdapter(config_data)
        
        # 모델 정보 확인
        info = adapter.get_model_info()
        self.assertIn("model_type", info)
        self.assertEqual(info["model_type"], "VITS")
        
        # 지원 기능 확인
        features = adapter.get_supported_features()
        self.assertTrue(features.get("speed_control"))
        self.assertTrue(features.get("noise_scale"))
    
    def test_styletts2_adapter(self):
        """StyleTTS2 어댑터 테스트"""
        config_data = config.MODEL_CONFIGS["styletts2"]
        adapter = StyleTTS2Adapter(config_data)
        
        # 모델 정보 확인
        info = adapter.get_model_info()
        self.assertIn("model_type", info)
        self.assertEqual(info["model_type"], "StyleTTS2")
        
        # 사용 가능한 스타일 확인
        styles = adapter.get_available_styles()
        self.assertIn("neutral", styles)
        
        # 커스텀 스타일 설정 테스트
        custom_style = {"weight": 1.5, "emotion": 0.5, "energy": 0.7}
        adapter.set_custom_style("test_style", custom_style)
        updated_styles = adapter.get_available_styles()
        self.assertIn("test_style", updated_styles)
    
    def test_tortoise_adapter(self):
        """Tortoise TTS 어댑터 테스트"""
        config_data = config.MODEL_CONFIGS["tortoise"]
        adapter = TortoiseTTSAdapter(config_data)
        
        # 모델 정보 확인
        info = adapter.get_model_info()
        self.assertIn("model_type", info)
        self.assertEqual(info["model_type"], "Tortoise TTS")
        
        # 사용 가능한 품질 설정 확인
        qualities = adapter.get_available_qualities()
        self.assertIn("standard", qualities)
        
        # 사용 가능한 속도 설정 확인
        speeds = adapter.get_available_speeds()
        self.assertIn("normal", speeds)
        
        # 생성 시간 추정 테스트
        estimated_time = adapter.estimate_generation_time(self.test_text)
        self.assertGreater(estimated_time, 0)
    
    def test_adapter_load_unload_cycle(self):
        """어댑터 로드/언로드 사이클 테스트"""
        for model_name in config.SUPPORTED_MODELS:
            with self.subTest(model=model_name):
                model_config = config.MODEL_CONFIGS.get(model_name, {})
                
                # 어댑터 생성
                if model_name == "coqui":
                    try:
                        adapter = CoquiTTSAdapter(model_config)
                    except ImportError:
                        continue
                elif model_name == "bark":
                    try:
                        adapter = BarkTTSAdapter(model_config)
                    except ImportError:
                        continue
                elif model_name == "vits":
                    adapter = VITSAdapter(model_config)
                elif model_name == "styletts2":
                    adapter = StyleTTS2Adapter(model_config)
                elif model_name == "tortoise":
                    adapter = TortoiseTTSAdapter(model_config)
                
                # 초기 상태 확인
                self.assertFalse(adapter.is_model_loaded())
                
                # 모델 로드 시도
                load_result = adapter.load_model()
                if load_result:
                    self.assertTrue(adapter.is_model_loaded())
                    
                    # 모델 언로드
                    adapter.unload_model()
                    self.assertFalse(adapter.is_model_loaded())
    
    def test_speech_generation_simulation(self):
        """음성 생성 시뮬레이션 테스트 (실제 생성 없이)"""
        # VITS 어댑터로 시뮬레이션 테스트 (다른 모델들은 외부 의존성 필요)
        config_data = config.MODEL_CONFIGS["vits"]
        adapter = VITSAdapter(config_data)
        
        # 모델 로드
        self.assertTrue(adapter.load_model())
        
        # 출력 파일 경로
        output_path = os.path.join(self.temp_dir, "test_output.wav")
        
        # 음성 생성 테스트
        result = adapter.generate_speech(self.test_text, output_path)
        self.assertTrue(result)
        
        # 파일 생성 확인
        self.assertTrue(os.path.exists(output_path))
        self.assertGreater(os.path.getsize(output_path), 0)
        
        # 모델 언로드
        adapter.unload_model()


class TestAdapterConfigurations(unittest.TestCase):
    """어댑터 설정 테스트"""
    
    def test_config_validation(self):
        """설정 유효성 검증 테스트"""
        # 모든 모델에 대한 설정이 존재하는지 확인
        for model_name in config.SUPPORTED_MODELS:
            self.assertIn(model_name, config.MODEL_CONFIGS)
            
            model_config = config.MODEL_CONFIGS[model_name]
            self.assertIsInstance(model_config, dict)
            self.assertGreater(len(model_config), 0)
    
    def test_default_values(self):
        """기본값 테스트"""
        # 기본 출력 포맷 확인
        self.assertIn(config.DEFAULT_OUTPUT_FORMAT, ['wav', 'mp3', 'flac'])
        
        # 기본 샘플레이트 확인
        self.assertGreater(config.DEFAULT_SAMPLE_RATE, 0)
        
        # 기본 출력 디렉토리 확인
        self.assertIsInstance(config.DEFAULT_OUTPUT_DIR, str)
    
    def test_model_specific_settings(self):
        """모델별 설정 테스트"""
        # Coqui 설정
        coqui_config = config.MODEL_CONFIGS["coqui"]
        self.assertIn("speed", coqui_config)
        self.assertIn("noise_factor", coqui_config)
        self.assertIn("model_name", coqui_config)
        
        # Bark 설정
        bark_config = config.MODEL_CONFIGS["bark"]
        self.assertIn("speed", bark_config)
        self.assertIn("speaker", bark_config)
        self.assertIn("emotion", bark_config)
        
        # VITS 설정
        vits_config = config.MODEL_CONFIGS["vits"]
        self.assertIn("speed", vits_config)
        self.assertIn("noise_scale", vits_config)
        self.assertIn("length_scale", vits_config)
        
        # StyleTTS2 설정
        style_config = config.MODEL_CONFIGS["styletts2"]
        self.assertIn("speed", style_config)
        self.assertIn("weight", style_config)
        self.assertIn("noise_level", style_config)
        
        # Tortoise 설정
        tortoise_config = config.MODEL_CONFIGS["tortoise"]
        self.assertIn("speed", tortoise_config)
        self.assertIn("quality", tortoise_config)
        self.assertIn("noise_level", tortoise_config)


if __name__ == "__main__":
    unittest.main()
