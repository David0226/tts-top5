#!/usr/bin/env python3
"""
TTS Top5 프로젝트 메인 프로그램
한국어 지원 무료 TTS 모델 5개 통합 프로그램

사용법: python3 main.py [텍스트폴더경로] [옵션]
"""

import sys
import argparse
import logging
from pathlib import Path
from typing import List, Dict, Any

# 프로젝트 모듈 import
from src.controller import UnifiedTTSController
from src.utils.text_processor import TextProcessor
from src.utils.file_manager import FileManager
import config


def setup_logging(verbose: bool = False) -> None:
    """로깅 설정"""
    level = logging.DEBUG if verbose else logging.INFO
    
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('tts_top5.log', encoding='utf-8')
        ]
    )


def parse_arguments() -> argparse.Namespace:
    """명령행 인자 파싱"""
    parser = argparse.ArgumentParser(
        description='TTS Top5 - 한국어 지원 무료 TTS 모델 5개 통합 프로그램',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
사용 예시:
  python3 main.py data/input                    # 기본 설정으로 모든 모델 사용
  python3 main.py data/input --model coqui      # Coqui TTS만 사용
  python3 main.py data/input --output custom/   # 출력 디렉토리 지정
  python3 main.py data/input --all-models       # 모든 모델로 음성 생성
  python3 main.py "안녕하세요" --text            # 직접 텍스트 입력

지원 모델: """ + ", ".join(config.SUPPORTED_MODELS)
    )
    
    # 필수 인자
    parser.add_argument(
        'input_path',
        help='입력 텍스트 파일/폴더 경로 또는 직접 텍스트 (--text 옵션과 함께)'
    )
    
    # 선택적 인자
    parser.add_argument(
        '--model', '-m',
        choices=config.SUPPORTED_MODELS,
        default='coqui',
        help='사용할 TTS 모델 (기본값: coqui)'
    )
    
    parser.add_argument(
        '--all-models', '-a',
        action='store_true',
        help='모든 지원되는 모델로 음성 생성'
    )
    
    parser.add_argument(
        '--output', '-o',
        default=config.DEFAULT_OUTPUT_DIR,
        help=f'출력 디렉토리 (기본값: {config.DEFAULT_OUTPUT_DIR})'
    )
    
    parser.add_argument(
        '--format', '-f',
        default=config.DEFAULT_OUTPUT_FORMAT,
        choices=['wav', 'mp3', 'flac'],
        help=f'출력 파일 포맷 (기본값: {config.DEFAULT_OUTPUT_FORMAT})'
    )
    
    parser.add_argument(
        '--text', '-t',
        action='store_true',
        help='입력을 텍스트 파일이 아닌 직접 텍스트로 처리'
    )
    
    parser.add_argument(
        '--prefix', '-p',
        default='output',
        help='출력 파일명 접두사 (기본값: output)'
    )
    
    parser.add_argument(
        '--max-length',
        type=int,
        default=500,
        help='최대 문장 길이 (기본값: 500)'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='상세한 로그 출력'
    )
    
    parser.add_argument(
        '--list-models',
        action='store_true',
        help='지원되는 모델 목록 출력 후 종료'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='실제 음성 생성 없이 처리 과정만 확인'
    )
    
    return parser.parse_args()


def list_supported_models() -> None:
    """지원되는 모델 목록 출력"""
    print("TTS Top5 - 지원되는 TTS 모델:")
    print("=" * 40)
    
    for i, model in enumerate(config.SUPPORTED_MODELS, 1):
        config_info = config.MODEL_CONFIGS.get(model, {})
        print(f"{i}. {model.upper()}")
        
        for key, value in config_info.items():
            print(f"   {key}: {value}")
        print()


def process_text_input(input_path: str, is_direct_text: bool, 
                      text_processor: TextProcessor, max_length: int) -> List[str]:
    """
    텍스트 입력을 처리합니다.
    
    Args:
        input_path: 입력 경로 또는 직접 텍스트
        is_direct_text: 직접 텍스트 여부
        text_processor: 텍스트 프로세서
        max_length: 최대 문장 길이
        
    Returns:
        List[str]: 처리된 텍스트 목록
    """
    logger = logging.getLogger(__name__)
    
    if is_direct_text:
        # 직접 텍스트 처리
        logger.info("Processing direct text input")
        text = input_path
    else:
        # 파일/폴더에서 텍스트 읽기
        input_path_obj = Path(input_path)
        
        if not input_path_obj.exists():
            logger.error(f"Input path does not exist: {input_path}")
            return []
        
        if input_path_obj.is_file():
            logger.info(f"Reading text from file: {input_path}")
            text = text_processor.read_text_file(input_path)
            if not text:
                logger.error("Failed to read text file")
                return []
        else:
            logger.info(f"Reading text from directory: {input_path}")
            text_files = text_processor.read_text_from_directory(input_path)
            if not text_files:
                logger.error("No text files found in directory")
                return []
            
            # 모든 텍스트 파일 내용 합치기
            text = "\n\n".join(text_files.values())
    
    # 텍스트 전처리
    logger.info("Preprocessing text...")
    processed_text = text_processor.preprocess_text(text)
    
    # 문장 단위로 분할
    sentences = text_processor.split_text_by_sentences(processed_text, max_length)
    
    logger.info(f"Text processed into {len(sentences)} sentences")
    return sentences


def generate_speech_with_model(controller: UnifiedTTSController, file_manager: FileManager,
                             model_name: str, sentences: List[str], 
                             output_dir: str, prefix: str, format_ext: str,
                             dry_run: bool = False) -> bool:
    """
    특정 모델로 음성을 생성합니다.
    
    Args:
        controller: TTS 컨트롤러
        file_manager: 파일 매니저
        model_name: 모델 이름
        sentences: 문장 목록
        output_dir: 출력 디렉토리
        prefix: 파일명 접두사
        format_ext: 파일 포맷
        dry_run: 드라이런 모드
        
    Returns:
        bool: 성공 여부
    """
    logger = logging.getLogger(__name__)
    
    logger.info(f"Starting speech generation with {model_name}")
    
    if dry_run:
        logger.info(f"[DRY RUN] Would generate {len(sentences)} audio files with {model_name}")
        return True
    
    # 모델 로드
    if not controller.load_model(model_name):
        logger.error(f"Failed to load model: {model_name}")
        return False
    
    success_count = 0
    total_sentences = len(sentences)
    
    for i, sentence in enumerate(sentences, 1):
        try:
            # 파일명 생성
            if total_sentences > 1:
                filename = file_manager.generate_output_filename(
                    model_name, f"{prefix}_{i:03d}", format_ext
                )
            else:
                filename = file_manager.generate_output_filename(
                    model_name, prefix, format_ext
                )
            
            # 출력 경로 생성
            output_path = file_manager.create_output_path(filename, output_dir)
            
            logger.info(f"[{i}/{total_sentences}] Generating: {filename}")
            logger.debug(f"Text: {sentence[:100]}...")
            
            # 음성 생성
            if controller.generate_speech(sentence, str(output_path), model_name):
                success_count += 1
                
                # 메타데이터 저장
                metadata = {
                    'model': model_name,
                    'text': sentence,
                    'sentence_index': i,
                    'total_sentences': total_sentences,
                    'model_config': config.MODEL_CONFIGS.get(model_name, {})
                }
                file_manager.save_generation_metadata(output_path, metadata)
                
                logger.info(f"✓ Generated: {output_path}")
            else:
                logger.error(f"✗ Failed to generate: {filename}")
                
        except Exception as e:
            logger.error(f"Error processing sentence {i}: {str(e)}")
    
    logger.info(f"Completed {model_name}: {success_count}/{total_sentences} files generated")
    return success_count > 0


def main() -> int:
    """메인 함수"""
    # 인자 파싱
    args = parse_arguments()
    
    # 로깅 설정
    setup_logging(args.verbose)
    logger = logging.getLogger(__name__)
    
    # 모델 목록 출력 모드
    if args.list_models:
        list_supported_models()
        return 0
    
    logger.info("TTS Top5 프로그램 시작")
    logger.info(f"입력: {args.input_path}")
    logger.info(f"출력 디렉토리: {args.output}")
    
    try:
        # 컴포넌트 초기화
        controller = UnifiedTTSController()
        text_processor = TextProcessor()
        file_manager = FileManager(args.output)
        
        # 텍스트 처리
        sentences = process_text_input(
            args.input_path, args.text, text_processor, args.max_length
        )
        
        if not sentences:
            logger.error("No text to process")
            return 1
        
        logger.info(f"Total sentences to process: {len(sentences)}")
        
        # 출력 디렉토리 정보
        if not args.dry_run:
            usage_info = file_manager.get_storage_usage()
            logger.info(f"Current storage usage: {usage_info.get('total_size_mb', 0)} MB")
        
        # 음성 생성
        overall_success = True
        
        if args.all_models:
            # 모든 모델 사용
            logger.info("Generating speech with all supported models")
            
            for model_name in config.SUPPORTED_MODELS:
                try:
                    success = generate_speech_with_model(
                        controller, file_manager, model_name, sentences,
                        args.output, args.prefix, args.format, args.dry_run
                    )
                    if not success:
                        overall_success = False
                        
                except Exception as e:
                    logger.error(f"Error with model {model_name}: {str(e)}")
                    overall_success = False
        
        else:
            # 지정된 모델만 사용
            success = generate_speech_with_model(
                controller, file_manager, args.model, sentences,
                args.output, args.prefix, args.format, args.dry_run
            )
            overall_success = success
        
        # 완료 정보
        if not args.dry_run:
            final_usage = file_manager.get_storage_usage()
            logger.info(f"Final storage usage: {final_usage.get('total_size_mb', 0)} MB")
            logger.info(f"Generated files: {final_usage.get('file_count', 0)}")
        
        if overall_success:
            logger.info("TTS Top5 프로그램 완료 ✓")
            return 0
        else:
            logger.error("일부 오류가 발생했습니다")
            return 1
            
    except KeyboardInterrupt:
        logger.info("사용자에 의해 중단됨")
        return 1
        
    except Exception as e:
        logger.error(f"예상치 못한 오류 발생: {str(e)}")
        return 1
        
    finally:
        # 리소스 정리
        try:
            controller.cleanup()
        except:
            pass


if __name__ == "__main__":
    sys.exit(main())
