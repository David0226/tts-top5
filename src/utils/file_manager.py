"""
파일 관리 유틸리티
음성 파일 저장, 파일명 생성, 디렉토리 관리 등
"""

import os
import logging
from typing import Optional, Dict, Any, List
from pathlib import Path
from datetime import datetime
import json


class FileManager:
    """파일 관리 클래스"""
    
    def __init__(self, base_output_dir: str = "data/output"):
        """
        파일 매니저 초기화
        
        Args:
            base_output_dir: 기본 출력 디렉토리
        """
        self.logger = logging.getLogger(__name__)
        self.base_output_dir = Path(base_output_dir)
        
        # 지원되는 오디오 포맷
        self.supported_formats = {'.wav', '.mp3', '.flac', '.ogg'}
        
        # 파일명 생성 규칙
        self.filename_template = "{prefix}_{model}_{timestamp}.{ext}"
        
        # 기본 출력 디렉토리 생성
        self._ensure_directory_exists(self.base_output_dir)
        
        self.logger.info(f"FileManager initialized with base directory: {self.base_output_dir}")
    
    def generate_output_filename(self, model_name: str, prefix: str = "output", 
                                format_ext: str = "wav", include_timestamp: bool = True) -> str:
        """
        출력 파일명을 생성합니다.
        
        Args:
            model_name: 사용된 TTS 모델 이름
            prefix: 파일명 접두사
            format_ext: 파일 확장자
            include_timestamp: 타임스탬프 포함 여부
            
        Returns:
            str: 생성된 파일명
        """
        try:
            if include_timestamp:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"{prefix}_{model_name}_{timestamp}.{format_ext}"
            else:
                filename = f"{prefix}_{model_name}.{format_ext}"
            
            # 파일명에서 불법 문자 제거
            filename = self._sanitize_filename(filename)
            
            return filename
            
        except Exception as e:
            self.logger.error(f"Error generating filename: {str(e)}")
            return f"output_{model_name}.{format_ext}"
    
    def create_output_path(self, filename: str, subdirectory: Optional[str] = None) -> Path:
        """
        출력 파일의 전체 경로를 생성합니다.
        
        Args:
            filename: 파일명
            subdirectory: 하위 디렉토리 (선택사항)
            
        Returns:
            Path: 생성된 파일 경로
        """
        try:
            if subdirectory:
                output_dir = self.base_output_dir / subdirectory
            else:
                output_dir = self.base_output_dir
            
            # 디렉토리 생성
            self._ensure_directory_exists(output_dir)
            
            return output_dir / filename
            
        except Exception as e:
            self.logger.error(f"Error creating output path: {str(e)}")
            return self.base_output_dir / filename
    
    def save_generation_metadata(self, audio_file_path: Path, metadata: Dict[str, Any]) -> bool:
        """
        음성 생성 메타데이터를 저장합니다.
        
        Args:
            audio_file_path: 음성 파일 경로
            metadata: 저장할 메타데이터
            
        Returns:
            bool: 저장 성공 여부
        """
        try:
            # 메타데이터 파일 경로 생성
            metadata_path = audio_file_path.with_suffix('.json')
            
            # 기본 메타데이터 추가
            full_metadata = {
                'audio_file': str(audio_file_path),
                'generation_time': datetime.now().isoformat(),
                'file_size': audio_file_path.stat().st_size if audio_file_path.exists() else 0,
                **metadata
            }
            
            # JSON 파일로 저장
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(full_metadata, f, ensure_ascii=False, indent=2)
            
            self.logger.info(f"Metadata saved: {metadata_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error saving metadata: {str(e)}")
            return False
    
    def load_generation_metadata(self, audio_file_path: Path) -> Optional[Dict[str, Any]]:
        """
        음성 생성 메타데이터를 로드합니다.
        
        Args:
            audio_file_path: 음성 파일 경로
            
        Returns:
            Optional[Dict[str, Any]]: 로드된 메타데이터 또는 None
        """
        try:
            metadata_path = audio_file_path.with_suffix('.json')
            
            if not metadata_path.exists():
                return None
            
            with open(metadata_path, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
            
            return metadata
            
        except Exception as e:
            self.logger.error(f"Error loading metadata: {str(e)}")
            return None
    
    def cleanup_old_files(self, days_to_keep: int = 30) -> int:
        """
        오래된 파일들을 정리합니다.
        
        Args:
            days_to_keep: 보관할 일수
            
        Returns:
            int: 삭제된 파일 수
        """
        try:
            from datetime import timedelta
            
            cutoff_date = datetime.now() - timedelta(days=days_to_keep)
            deleted_count = 0
            
            # 모든 파일 검사
            for file_path in self.base_output_dir.rglob('*'):
                if file_path.is_file():
                    file_modified = datetime.fromtimestamp(file_path.stat().st_mtime)
                    
                    if file_modified < cutoff_date:
                        try:
                            file_path.unlink()
                            deleted_count += 1
                            self.logger.debug(f"Deleted old file: {file_path}")
                        except Exception as e:
                            self.logger.warning(f"Failed to delete {file_path}: {str(e)}")
            
            self.logger.info(f"Cleaned up {deleted_count} old files")
            return deleted_count
            
        except Exception as e:
            self.logger.error(f"Error during cleanup: {str(e)}")
            return 0
    
    def get_output_files(self, model_name: Optional[str] = None, 
                        file_extension: Optional[str] = None) -> List[Path]:
        """
        출력 파일 목록을 반환합니다.
        
        Args:
            model_name: 특정 모델의 파일만 필터링 (선택사항)
            file_extension: 특정 확장자만 필터링 (선택사항)
            
        Returns:
            List[Path]: 파일 경로 목록
        """
        try:
            files = []
            
            for file_path in self.base_output_dir.rglob('*'):
                if file_path.is_file():
                    # 확장자 필터링
                    if file_extension and file_path.suffix.lower() != f'.{file_extension.lower()}':
                        continue
                    
                    # 모델명 필터링
                    if model_name and model_name not in file_path.stem:
                        continue
                    
                    files.append(file_path)
            
            # 수정 시간순으로 정렬 (최신 먼저)
            files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            
            return files
            
        except Exception as e:
            self.logger.error(f"Error getting output files: {str(e)}")
            return []
    
    def get_storage_usage(self) -> Dict[str, Any]:
        """
        저장소 사용량 정보를 반환합니다.
        
        Returns:
            Dict[str, Any]: 저장소 사용량 정보
        """
        try:
            total_size = 0
            file_count = 0
            file_types = {}
            
            for file_path in self.base_output_dir.rglob('*'):
                if file_path.is_file():
                    size = file_path.stat().st_size
                    total_size += size
                    file_count += 1
                    
                    # 파일 타입별 통계
                    ext = file_path.suffix.lower()
                    if ext not in file_types:
                        file_types[ext] = {'count': 0, 'size': 0}
                    file_types[ext]['count'] += 1
                    file_types[ext]['size'] += size
            
            return {
                'total_size_bytes': total_size,
                'total_size_mb': round(total_size / (1024 * 1024), 2),
                'file_count': file_count,
                'file_types': file_types,
                'base_directory': str(self.base_output_dir)
            }
            
        except Exception as e:
            self.logger.error(f"Error getting storage usage: {str(e)}")
            return {}
    
    def backup_files(self, backup_dir: str) -> bool:
        """
        파일들을 백업합니다.
        
        Args:
            backup_dir: 백업 디렉토리
            
        Returns:
            bool: 백업 성공 여부
        """
        try:
            import shutil
            
            backup_path = Path(backup_dir)
            backup_path.mkdir(parents=True, exist_ok=True)
            
            # 타임스탬프가 포함된 백업 폴더 생성
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_folder = backup_path / f"tts_backup_{timestamp}"
            
            # 전체 출력 디렉토리 복사
            shutil.copytree(self.base_output_dir, backup_folder)
            
            self.logger.info(f"Files backed up to: {backup_folder}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error during backup: {str(e)}")
            return False
    
    def _ensure_directory_exists(self, directory: Path) -> None:
        """디렉토리가 존재하는지 확인하고 없으면 생성합니다."""
        try:
            directory.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            self.logger.error(f"Error creating directory {directory}: {str(e)}")
    
    def _sanitize_filename(self, filename: str) -> str:
        """파일명에서 불법 문자를 제거합니다."""
        import re
        
        # 윈도우/리눅스에서 불법인 문자들 제거
        illegal_chars = r'[<>:"/\\|?*]'
        sanitized = re.sub(illegal_chars, '_', filename)
        
        # 연속된 언더스코어 제거
        sanitized = re.sub(r'_+', '_', sanitized)
        
        return sanitized
    
    def verify_audio_file(self, file_path: Path) -> Dict[str, Any]:
        """
        오디오 파일의 유효성을 검증합니다.
        
        Args:
            file_path: 검증할 오디오 파일 경로
            
        Returns:
            Dict[str, Any]: 검증 결과
        """
        try:
            result = {
                'is_valid': False,
                'file_exists': file_path.exists(),
                'file_size': 0,
                'duration': 0,
                'sample_rate': 0,
                'channels': 0,
                'format': None,
                'error': None
            }
            
            if not file_path.exists():
                result['error'] = "File does not exist"
                return result
            
            result['file_size'] = file_path.stat().st_size
            
            # 오디오 파일 정보 추출 시도
            try:
                import librosa
                y, sr = librosa.load(str(file_path), sr=None)
                
                result['duration'] = len(y) / sr
                result['sample_rate'] = sr
                result['channels'] = 1 if y.ndim == 1 else y.shape[0]
                result['format'] = file_path.suffix.lower()
                result['is_valid'] = True
                
            except ImportError:
                # librosa가 없으면 기본 검증만
                if result['file_size'] > 0:
                    result['is_valid'] = True
                    result['format'] = file_path.suffix.lower()
                else:
                    result['error'] = "File is empty"
            
            return result
            
        except Exception as e:
            return {
                'is_valid': False,
                'error': str(e)
            }
