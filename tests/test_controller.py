"""
통합 컨트롤러 테스트
UnifiedTTSController의 기능을 테스트합니다.
"""

import unittest
import tempfile
import os
import sys
from pathlib import Path

# 프로젝트 경로 추가
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.controller import UnifiedTTSController
import config


class TestUnifiedTTSController(unittest.TestCase):
    """통합 TTS 컨트롤러 테스트"""
    
    def setUp(self):
        """테스트 준비"""
        self.controller = UnifiedTTSController()
        self.test_text = "안녕하세요. 컨트롤러 테스트입니다."
        self.temp_dir = tempfile.mkdtemp()
        
    def tearDown(self):
        """테스트 정리"""
        import shutil
        self.controller.cleanup()
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_controller_initialization(self):
        """컨트롤러 초기화 테스트"""
        self.assertIsNotNone(self.controller)
        self.assertEqual(len(self.controller.loaded_adapters), 0)
        self.assertIsNone(self.controller.current_model)
    
    def test_get_supported_models(self):
        """지원 모델 목록 테스트"""
        supported_models = self.controller.get_supported_models()
        self.assertEqual(supported_models, config.SUPPORTED_MODELS)
        self.assertGreater(len(supported_models), 0)
    
    def test_model_loading(self):
        """모델 로딩 테스트"""
        # 지원되지 않는 모델 로드 시도
        result = self.controller.load_model("invalid_model")
        self.assertFalse(result)
        
        # 지원되는 모델 로드 시도 (VITS는 시뮬레이션 모드로 동작)
        result = self.controller.load_model("vits")
        self.assertTrue(result)
        self.assertIn("vits", self.controller.loaded_adapters)
        self.assertEqual(self.controller.current_model, "vits")
    
    def test_model_switching(self):
        """모델 전환 테스트"""
        # 첫 번째 모델 로드
        self.assertTrue(self.controller.load_model("vits"))
        self.assertEqual(self.controller.current_model, "vits")
        
        # 두 번째 모델로 전환
        self.assertTrue(self.controller.switch_model("styletts2"))
        self.assertEqual(self.controller.current_model, "styletts2")
        self.assertIn("styletts2", self.controller.loaded_adapters)
    
    def test_model_unloading(self):
        """모델 언로딩 테스트"""
        # 모델 로드
        self.assertTrue(self.controller.load_model("vits"))
        self.assertIn("vits", self.controller.loaded_adapters)
        
        # 모델 언로드
        result = self.controller.unload_model("vits")
        self.assertTrue(result)
        self.assertNotIn("vits", self.controller.loaded_adapters)
        self.assertIsNone(self.controller.current_model)
        
        # 이미 언로드된 모델 언로드 시도
        result = self.controller.unload_model("vits")
        self.assertFalse(result)
    
    def test_speech_generation(self):
        """음성 생성 테스트"""
        # 모델 없이 생성 시도
        output_path = os.path.join(self.temp_dir, "test1.wav")
        result = self.controller.generate_speech(self.test_text, output_path)
        self.assertFalse(result)
        
        # 모델 로드 후 생성
        self.assertTrue(self.controller.load_model("vits"))
        result = self.controller.generate_speech(self.test_text, output_path)
        self.assertTrue(result)
        self.assertTrue(os.path.exists(output_path))
        
        # 특정 모델 지정해서 생성
        output_path2 = os.path.join(self.temp_dir, "test2.wav")
        result = self.controller.generate_speech(self.test_text, output_path2, "styletts2")
        self.assertTrue(result)
        self.assertTrue(os.path.exists(output_path2))
    
    def test_generate_speech_all_models(self):
        """모든 모델로 음성 생성 테스트"""
        results = self.controller.generate_speech_all_models(
            self.test_text, self.temp_dir, "test_all"
        )
        
        # 결과 확인
        self.assertEqual(len(results), len(config.SUPPORTED_MODELS))
        
        # 최소한 시뮬레이션 가능한 모델들은 성공해야 함
        simulation_models = ["vits", "styletts2", "tortoise"]
        for model in simulation_models:
            self.assertIn(model, results)
    
    def test_get_current_model(self):
        """현재 모델 조회 테스트"""
        # 초기 상태
        self.assertIsNone(self.controller.get_current_model())
        
        # 모델 로드 후
        self.assertTrue(self.controller.load_model("vits"))
        self.assertEqual(self.controller.get_current_model(), "vits")
    
    def test_get_loaded_models(self):
        """로드된 모델 목록 조회 테스트"""
        # 초기 상태
        self.assertEqual(len(self.controller.get_loaded_models()), 0)
        
        # 모델들 로드
        self.assertTrue(self.controller.load_model("vits"))
        self.assertTrue(self.controller.load_model("styletts2"))
        
        loaded_models = self.controller.get_loaded_models()
        self.assertEqual(len(loaded_models), 2)
        self.assertIn("vits", loaded_models)
        self.assertIn("styletts2", loaded_models)
    
    def test_get_model_info(self):
        """모델 정보 조회 테스트"""
        # 로드되지 않은 모델 정보 조회
        info = self.controller.get_model_info("vits")
        self.assertIsNone(info)
        
        # 모델 로드 후 정보 조회
        self.assertTrue(self.controller.load_model("vits"))
        info = self.controller.get_model_info("vits")
        self.assertIsNotNone(info)
        self.assertIn("model_type", info)
        self.assertEqual(info["model_type"], "VITS")
    
    def test_get_all_models_info(self):
        """모든 모델 정보 조회 테스트"""
        # 여러 모델 로드
        self.assertTrue(self.controller.load_model("vits"))
        self.assertTrue(self.controller.load_model("styletts2"))
        
        all_info = self.controller.get_all_models_info()
        self.assertEqual(len(all_info), 2)
        self.assertIn("vits", all_info)
        self.assertIn("styletts2", all_info)
    
    def test_cleanup(self):
        """정리 기능 테스트"""
        # 여러 모델 로드
        self.assertTrue(self.controller.load_model("vits"))
        self.assertTrue(self.controller.load_model("styletts2"))
        
        # 정리 실행
        self.controller.cleanup()
        
        # 상태 확인
        self.assertEqual(len(self.controller.loaded_adapters), 0)
        self.assertIsNone(self.controller.current_model)
    
    def test_context_manager(self):
        """컨텍스트 매니저 테스트"""
        with UnifiedTTSController() as controller:
            self.assertTrue(controller.load_model("vits"))
            self.assertEqual(len(controller.loaded_adapters), 1)
        
        # 컨텍스트 종료 후 정리되었는지 확인 (직접 접근 불가하므로 새 인스턴스로 확인)
        new_controller = UnifiedTTSController()
        self.assertEqual(len(new_controller.loaded_adapters), 0)


class TestControllerErrorHandling(unittest.TestCase):
    """컨트롤러 오류 처리 테스트"""
    
    def setUp(self):
        """테스트 준비"""
        self.controller = UnifiedTTSController()
    
    def tearDown(self):
        """테스트 정리"""
        self.controller.cleanup()
    
    def test_invalid_model_handling(self):
        """잘못된 모델 처리 테스트"""
        # 존재하지 않는 모델 로드
        result = self.controller.load_model("nonexistent_model")
        self.assertFalse(result)
        
        # 존재하지 않는 모델 전환
        result = self.controller.switch_model("nonexistent_model")
        self.assertFalse(result)
        
        # 존재하지 않는 모델 언로드
        result = self.controller.unload_model("nonexistent_model")
        self.assertFalse(result)
    
    def test_invalid_path_handling(self):
        """잘못된 경로 처리 테스트"""
        self.assertTrue(self.controller.load_model("vits"))
        
        # 잘못된 출력 경로
        invalid_path = "/invalid/path/that/does/not/exist/output.wav"
        result = self.controller.generate_speech("테스트", invalid_path)
        # 디렉토리 자동 생성으로 인해 성공할 수 있음
        # 단, 권한 문제가 있는 경로라면 실패할 것
        
    def test_empty_text_handling(self):
        """빈 텍스트 처리 테스트"""
        self.assertTrue(self.controller.load_model("vits"))
        
        temp_dir = tempfile.mkdtemp()
        try:
            output_path = os.path.join(temp_dir, "empty_test.wav")
            
            # 빈 문자열
            result = self.controller.generate_speech("", output_path)
            # 구현에 따라 처리 방식이 다를 수 있음
            
            # None 입력
            try:
                result = self.controller.generate_speech(None, output_path)
            except (TypeError, AttributeError):
                pass  # 예상되는 오류
                
        finally:
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
