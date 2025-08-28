"""
유틸리티 모듈 테스트
TextProcessor와 FileManager의 기능을 테스트합니다.
"""

import unittest
import tempfile
import os
import json
from pathlib import Path
import sys

# 프로젝트 경로 추가
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.utils.text_processor import TextProcessor
from src.utils.file_manager import FileManager


class TestTextProcessor(unittest.TestCase):
    """텍스트 프로세서 테스트"""
    
    def setUp(self):
        """테스트 준비"""
        self.processor = TextProcessor()
        self.temp_dir = tempfile.mkdtemp()
        
    def tearDown(self):
        """테스트 정리"""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_text_file_reading(self):
        """텍스트 파일 읽기 테스트"""
        # 테스트 파일 생성
        test_file = Path(self.temp_dir) / "test.txt"
        test_content = "안녕하세요.\n테스트 파일입니다."
        
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write(test_content)
        
        # 파일 읽기
        content = self.processor.read_text_file(str(test_file))
        self.assertEqual(content, test_content)
        
        # 존재하지 않는 파일
        content = self.processor.read_text_file("nonexistent.txt")
        self.assertIsNone(content)
    
    def test_directory_reading(self):
        """디렉토리 읽기 테스트"""
        # 테스트 파일들 생성
        files = {
            "file1.txt": "첫 번째 파일",
            "file2.md": "두 번째 파일",
            "file3.rst": "세 번째 파일"
        }
        
        for filename, content in files.items():
            file_path = Path(self.temp_dir) / filename
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
        
        # 디렉토리 읽기
        results = self.processor.read_text_from_directory(self.temp_dir)
        
        self.assertEqual(len(results), 3)
        for filename in files.keys():
            self.assertIn(filename, results)
    
    def test_text_preprocessing(self):
        """텍스트 전처리 테스트"""
        # URL과 이메일이 포함된 텍스트
        text = """
        안녕하세요. 
        이메일: test@example.com
        웹사이트: https://example.com
        연락 바랍니다.
        """
        
        # 기본 전처리
        processed = self.processor.preprocess_text(text)
        self.assertNotIn("test@example.com", processed)
        self.assertNotIn("https://example.com", processed)
        
        # URL만 제거
        processed = self.processor.preprocess_text(text, remove_emails=False)
        self.assertIn("test@example.com", processed)
        self.assertNotIn("https://example.com", processed)
    
    def test_sentence_splitting(self):
        """문장 분할 테스트"""
        text = "안녕하세요. 반갑습니다! 오늘 날씨가 좋네요? 그렇습니다."
        
        sentences = self.processor.split_text_by_sentences(text)
        self.assertGreater(len(sentences), 1)
        
        # 각 문장이 공백이 아닌지 확인
        for sentence in sentences:
            self.assertGreater(len(sentence.strip()), 0)
    
    def test_long_sentence_splitting(self):
        """긴 문장 분할 테스트"""
        # 매우 긴 문장 생성
        long_text = "이것은 " + "매우 " * 100 + "긴 문장입니다."
        
        sentences = self.processor.split_text_by_sentences(long_text, max_length=50)
        
        # 모든 문장이 최대 길이를 초과하지 않는지 확인
        for sentence in sentences:
            self.assertLessEqual(len(sentence), 50)
    
    def test_metadata_extraction(self):
        """메타데이터 추출 테스트"""
        text = """
        안녕하세요. 반갑습니다.
        이메일: test@example.com
        웹사이트: https://example.com
        한국어와 English가 섞여있습니다.
        """
        
        metadata = self.processor.extract_metadata(text)
        
        self.assertIn('character_count', metadata)
        self.assertIn('word_count', metadata)
        self.assertIn('line_count', metadata)
        self.assertIn('korean_ratio', metadata)
        self.assertIn('has_urls', metadata)
        self.assertIn('has_emails', metadata)
        self.assertIn('estimated_speech_duration', metadata)
        
        self.assertTrue(metadata['has_urls'])
        self.assertTrue(metadata['has_emails'])
        self.assertGreater(metadata['korean_ratio'], 0)
    
    def test_korean_text_normalization(self):
        """한국어 텍스트 정규화 테스트"""
        text = "숫자 123과 영어 AI, TTS가 포함된 텍스트입니다."
        
        normalized = self.processor.preprocess_text(text, normalize_korean=True)
        
        # 숫자가 한국어로 변환되었는지 확인 (간단한 숫자의 경우)
        self.assertNotIn("123", normalized)
        
        # 영어 약어가 변환되었는지 확인
        self.assertNotIn("AI", normalized)
        self.assertIn("에이아이", normalized)


class TestFileManager(unittest.TestCase):
    """파일 매니저 테스트"""
    
    def setUp(self):
        """테스트 준비"""
        self.temp_dir = tempfile.mkdtemp()
        self.file_manager = FileManager(self.temp_dir)
        
    def tearDown(self):
        """테스트 정리"""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_initialization(self):
        """초기화 테스트"""
        self.assertTrue(Path(self.temp_dir).exists())
        self.assertEqual(self.file_manager.base_output_dir, Path(self.temp_dir))
    
    def test_filename_generation(self):
        """파일명 생성 테스트"""
        # 기본 파일명 생성
        filename = self.file_manager.generate_output_filename("coqui")
        self.assertIn("coqui", filename)
        self.assertTrue(filename.endswith(".wav"))
        
        # 커스텀 설정
        filename = self.file_manager.generate_output_filename(
            "bark", prefix="test", format_ext="mp3", include_timestamp=False
        )
        self.assertEqual(filename, "test_bark.mp3")
    
    def test_output_path_creation(self):
        """출력 경로 생성 테스트"""
        # 기본 경로
        path = self.file_manager.create_output_path("test.wav")
        expected_path = Path(self.temp_dir) / "test.wav"
        self.assertEqual(path, expected_path)
        
        # 하위 디렉토리 포함
        path = self.file_manager.create_output_path("test.wav", "subdir")
        expected_path = Path(self.temp_dir) / "subdir" / "test.wav"
        self.assertEqual(path, expected_path)
        self.assertTrue(path.parent.exists())
    
    def test_metadata_saving_loading(self):
        """메타데이터 저장/로드 테스트"""
        # 테스트 오디오 파일 생성 (더미)
        audio_path = Path(self.temp_dir) / "test.wav"
        with open(audio_path, 'wb') as f:
            f.write(b'dummy audio data')
        
        # 메타데이터 저장
        metadata = {
            'model': 'coqui',
            'text': '테스트 텍스트',
            'duration': 5.0
        }
        
        result = self.file_manager.save_generation_metadata(audio_path, metadata)
        self.assertTrue(result)
        
        # 메타데이터 파일 존재 확인
        metadata_path = audio_path.with_suffix('.json')
        self.assertTrue(metadata_path.exists())
        
        # 메타데이터 로드
        loaded_metadata = self.file_manager.load_generation_metadata(audio_path)
        self.assertIsNotNone(loaded_metadata)
        self.assertEqual(loaded_metadata['model'], 'coqui')
        self.assertEqual(loaded_metadata['text'], '테스트 텍스트')
        self.assertIn('generation_time', loaded_metadata)
    
    def test_file_listing(self):
        """파일 목록 조회 테스트"""
        # 테스트 파일들 생성
        files = [
            "output_coqui_001.wav",
            "output_bark_001.wav",
            "output_coqui_002.mp3",
            "metadata.json"
        ]
        
        for filename in files:
            file_path = Path(self.temp_dir) / filename
            with open(file_path, 'w') as f:
                f.write('test')
        
        # 모든 파일 조회
        all_files = self.file_manager.get_output_files()
        self.assertGreater(len(all_files), 0)
        
        # 특정 모델 파일만 조회
        coqui_files = self.file_manager.get_output_files(model_name="coqui")
        coqui_filenames = [f.name for f in coqui_files]
        self.assertIn("output_coqui_001.wav", coqui_filenames)
        self.assertIn("output_coqui_002.mp3", coqui_filenames)
        self.assertNotIn("output_bark_001.wav", coqui_filenames)
        
        # 특정 확장자만 조회
        wav_files = self.file_manager.get_output_files(file_extension="wav")
        wav_filenames = [f.name for f in wav_files]
        self.assertIn("output_coqui_001.wav", wav_filenames)
        self.assertIn("output_bark_001.wav", wav_filenames)
        self.assertNotIn("output_coqui_002.mp3", wav_filenames)
    
    def test_storage_usage(self):
        """저장소 사용량 조회 테스트"""
        # 테스트 파일들 생성
        test_files = {
            "file1.wav": b'x' * 1000,  # 1KB
            "file2.mp3": b'x' * 2000,  # 2KB
            "file3.json": b'x' * 500   # 0.5KB
        }
        
        for filename, data in test_files.items():
            file_path = Path(self.temp_dir) / filename
            with open(file_path, 'wb') as f:
                f.write(data)
        
        usage = self.file_manager.get_storage_usage()
        
        self.assertIn('total_size_bytes', usage)
        self.assertIn('total_size_mb', usage)
        self.assertIn('file_count', usage)
        self.assertIn('file_types', usage)
        
        self.assertEqual(usage['file_count'], 3)
        self.assertEqual(usage['total_size_bytes'], 3500)
    
    def test_cleanup_old_files(self):
        """오래된 파일 정리 테스트"""
        # 테스트 파일 생성
        test_file = Path(self.temp_dir) / "old_file.wav"
        with open(test_file, 'w') as f:
            f.write('test')
        
        # 파일 수정 시간을 과거로 설정
        import time
        old_time = time.time() - (32 * 24 * 60 * 60)  # 32일 전
        os.utime(test_file, (old_time, old_time))
        
        # 정리 실행
        deleted_count = self.file_manager.cleanup_old_files(days_to_keep=30)
        
        self.assertGreater(deleted_count, 0)
        self.assertFalse(test_file.exists())
    
    def test_audio_file_verification(self):
        """오디오 파일 검증 테스트"""
        # 존재하지 않는 파일
        result = self.file_manager.verify_audio_file(Path("nonexistent.wav"))
        self.assertFalse(result['is_valid'])
        self.assertFalse(result['file_exists'])
        
        # 빈 파일
        empty_file = Path(self.temp_dir) / "empty.wav"
        empty_file.touch()
        result = self.file_manager.verify_audio_file(empty_file)
        self.assertFalse(result['is_valid'])
        self.assertEqual(result['file_size'], 0)
        
        # 더미 데이터가 있는 파일
        dummy_file = Path(self.temp_dir) / "dummy.wav"
        with open(dummy_file, 'wb') as f:
            f.write(b'x' * 1000)
        result = self.file_manager.verify_audio_file(dummy_file)
        self.assertTrue(result['file_exists'])
        self.assertEqual(result['file_size'], 1000)
    
    def test_filename_sanitization(self):
        """파일명 정리 테스트"""
        # 불법 문자가 포함된 파일명
        dirty_filename = 'test<>:"/\\|?*file.wav'
        clean_filename = self.file_manager._sanitize_filename(dirty_filename)
        
        # 불법 문자가 제거되었는지 확인
        illegal_chars = '<>:"/\\|?*'
        for char in illegal_chars:
            self.assertNotIn(char, clean_filename)


if __name__ == "__main__":
    unittest.main()
