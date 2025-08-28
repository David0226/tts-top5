#!/usr/bin/env python3
"""
TTS Top5 프로젝트 테스트 실행 스크립트
모든 테스트를 실행하고 결과를 보고합니다.
"""

import sys
import unittest
import argparse
import os
from pathlib import Path

# 프로젝트 경로 추가
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def run_all_tests(verbose=False):
    """모든 테스트를 실행합니다."""
    # 테스트 디렉토리
    test_dir = Path(__file__).parent / "tests"
    
    # 테스트 로더 생성
    loader = unittest.TestLoader()
    
    # 모든 테스트 발견
    suite = loader.discover(str(test_dir), pattern="test_*.py")
    
    # 테스트 실행
    verbosity = 2 if verbose else 1
    runner = unittest.TextTestRunner(verbosity=verbosity)
    
    print("TTS Top5 프로젝트 테스트 시작")
    print("=" * 50)
    
    result = runner.run(suite)
    
    print("\n" + "=" * 50)
    print("테스트 결과 요약:")
    print(f"실행된 테스트: {result.testsRun}")
    print(f"실패: {len(result.failures)}")
    print(f"오류: {len(result.errors)}")
    
    if result.failures:
        print("\n실패한 테스트:")
        for test, traceback in result.failures:
            print(f"- {test}: {traceback.split('AssertionError:')[-1].strip()}")
    
    if result.errors:
        print("\n오류가 발생한 테스트:")
        for test, traceback in result.errors:
            print(f"- {test}: {traceback.split('Error:')[-1].strip()}")
    
    success = len(result.failures) == 0 and len(result.errors) == 0
    if success:
        print("\n✅ 모든 테스트가 성공했습니다!")
    else:
        print("\n❌ 일부 테스트가 실패했습니다.")
    
    return success


def run_specific_test(test_module, verbose=False):
    """특정 테스트 모듈을 실행합니다."""
    try:
        # 테스트 모듈 import
        module = __import__(f"tests.{test_module}", fromlist=[''])
        
        # 테스트 스위트 생성
        loader = unittest.TestLoader()
        suite = loader.loadTestsFromModule(module)
        
        # 테스트 실행
        verbosity = 2 if verbose else 1
        runner = unittest.TextTestRunner(verbosity=verbosity)
        
        print(f"{test_module} 테스트 실행")
        print("=" * 30)
        
        result = runner.run(suite)
        
        success = len(result.failures) == 0 and len(result.errors) == 0
        return success
        
    except ImportError as e:
        print(f"테스트 모듈을 찾을 수 없습니다: {test_module}")
        print(f"오류: {e}")
        return False


def check_dependencies():
    """테스트에 필요한 의존성을 확인합니다."""
    required_modules = [
        'unittest',
        'tempfile',
        'pathlib',
        'json'
    ]
    
    optional_modules = [
        ('TTS', 'Coqui TTS 테스트용'),
        ('bark', 'Bark AI 테스트용'),
        ('librosa', '오디오 처리 테스트용'),
        ('soundfile', '오디오 파일 I/O 테스트용')
    ]
    
    print("의존성 확인:")
    print("-" * 30)
    
    # 필수 모듈 확인
    all_required_available = True
    for module in required_modules:
        try:
            __import__(module)
            print(f"✅ {module}: 사용 가능")
        except ImportError:
            print(f"❌ {module}: 필수 모듈이 없습니다")
            all_required_available = False
    
    # 선택적 모듈 확인
    print("\n선택적 의존성:")
    for module, description in optional_modules:
        try:
            __import__(module)
            print(f"✅ {module}: 사용 가능 - {description}")
        except ImportError:
            print(f"⚠️  {module}: 없음 - {description}")
    
    return all_required_available


def create_test_report():
    """테스트 보고서를 생성합니다."""
    import io
    from contextlib import redirect_stdout, redirect_stderr
    
    # 출력 캡처
    stdout_capture = io.StringIO()
    stderr_capture = io.StringIO()
    
    try:
        with redirect_stdout(stdout_capture), redirect_stderr(stderr_capture):
            success = run_all_tests(verbose=True)
        
        # 보고서 작성
        report_content = f"""# TTS Top5 프로젝트 테스트 보고서

## 실행 정보
- 실행 시간: {__import__('datetime').datetime.now().isoformat()}
- Python 버전: {sys.version}
- 플랫폼: {sys.platform}

## 테스트 결과
{'성공' if success else '실패'}

## 상세 로그
```
{stdout_capture.getvalue()}
```

## 오류 로그
```
{stderr_capture.getvalue()}
```
"""
        
        # 보고서 파일 저장
        report_path = Path(__file__).parent / "test_report.md"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        print(f"\n📋 테스트 보고서가 생성되었습니다: {report_path}")
        return success
        
    except Exception as e:
        print(f"보고서 생성 중 오류 발생: {e}")
        return False


def main():
    """메인 함수"""
    parser = argparse.ArgumentParser(description="TTS Top5 프로젝트 테스트 실행")
    
    parser.add_argument(
        '--module', '-m',
        help='실행할 특정 테스트 모듈 (예: test_adapters)'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='상세한 출력'
    )
    
    parser.add_argument(
        '--check-deps',
        action='store_true',
        help='의존성만 확인하고 종료'
    )
    
    parser.add_argument(
        '--report',
        action='store_true',
        help='테스트 보고서 생성'
    )
    
    args = parser.parse_args()
    
    # 의존성 확인
    if args.check_deps:
        success = check_dependencies()
        return 0 if success else 1
    
    # 의존성 사전 확인
    if not check_dependencies():
        print("\n⚠️  일부 필수 의존성이 누락되었습니다.")
        print("pip install -r requirements.txt 를 실행하여 의존성을 설치하세요.")
        return 1
    
    # 테스트 실행
    if args.report:
        success = create_test_report()
    elif args.module:
        success = run_specific_test(args.module, args.verbose)
    else:
        success = run_all_tests(args.verbose)
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
