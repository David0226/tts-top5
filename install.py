#!/usr/bin/env python3
"""
TTS Top5 프로젝트 설치 스크립트
프로젝트 의존성을 설치하고 환경을 설정합니다.
"""

import sys
import subprocess
import os
import platform
from pathlib import Path


def check_python_version():
    """Python 버전을 확인합니다."""
    major, minor = sys.version_info[:2]
    
    if major < 3 or (major == 3 and minor < 8):
        print("❌ Python 3.8 이상이 필요합니다.")
        print(f"현재 버전: Python {major}.{minor}")
        print("Python을 업그레이드하고 다시 시도하세요.")
        return False
    
    print(f"✅ Python {major}.{minor} 확인됨")
    return True


def check_pip():
    """pip 설치 여부를 확인합니다."""
    try:
        import pip
        print("✅ pip 확인됨")
        return True
    except ImportError:
        print("❌ pip이 설치되지 않았습니다.")
        print("pip을 설치하고 다시 시도하세요.")
        return False


def install_requirements():
    """requirements.txt의 패키지들을 설치합니다."""
    requirements_file = Path(__file__).parent / "requirements.txt"
    
    if not requirements_file.exists():
        print("❌ requirements.txt 파일을 찾을 수 없습니다.")
        return False
    
    print("📦 의존성 패키지 설치 중...")
    
    try:
        # pip 업그레이드
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "--upgrade", "pip"
        ])
        
        # requirements 설치
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", str(requirements_file)
        ])
        
        print("✅ 의존성 패키지 설치 완료")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 패키지 설치 실패: {e}")
        return False


def install_optional_dependencies():
    """선택적 의존성들을 설치합니다."""
    optional_packages = [
        ("torch", "PyTorch (GPU 지원용)", "torch torchvision torchaudio"),
        ("ffmpeg-python", "FFmpeg Python 바인딩", "ffmpeg-python"),
    ]
    
    print("\n🔧 선택적 의존성 설치:")
    
    for package, description, install_command in optional_packages:
        response = input(f"{description}을(를) 설치하시겠습니까? (y/N): ").lower()
        
        if response in ['y', 'yes']:
            try:
                subprocess.check_call([
                    sys.executable, "-m", "pip", "install"
                ] + install_command.split())
                print(f"✅ {package} 설치 완료")
            except subprocess.CalledProcessError:
                print(f"⚠️  {package} 설치 실패 (수동 설치 필요할 수 있음)")


def setup_directories():
    """필요한 디렉토리들을 생성합니다."""
    directories = [
        "data/input",
        "data/output",
        "logs"
    ]
    
    print("\n📁 디렉토리 설정:")
    
    for directory in directories:
        dir_path = Path(__file__).parent / directory
        dir_path.mkdir(parents=True, exist_ok=True)
        print(f"✅ {directory} 디렉토리 생성")


def check_system_requirements():
    """시스템 요구사항을 확인합니다."""
    print("\n💻 시스템 정보:")
    print(f"운영체제: {platform.system()} {platform.release()}")
    print(f"아키텍처: {platform.machine()}")
    print(f"Python 경로: {sys.executable}")
    
    # 메모리 확인 (가능한 경우)
    try:
        import psutil
        memory = psutil.virtual_memory()
        print(f"메모리: {memory.total // (1024**3)}GB (사용 가능: {memory.available // (1024**3)}GB)")
        
        if memory.total < 4 * (1024**3):  # 4GB 미만
            print("⚠️  권장 메모리: 4GB 이상")
    except ImportError:
        print("메모리 정보를 확인할 수 없습니다 (psutil 미설치)")
    
    # GPU 확인
    try:
        import torch
        if torch.cuda.is_available():
            gpu_count = torch.cuda.device_count()
            gpu_name = torch.cuda.get_device_name(0)
            print(f"GPU: {gpu_count}개 감지됨 ({gpu_name})")
        else:
            print("GPU: 감지되지 않음 (CPU 모드로 실행)")
    except ImportError:
        print("GPU 정보를 확인할 수 없습니다 (PyTorch 미설치)")


def run_initial_test():
    """초기 테스트를 실행합니다."""
    print("\n🧪 초기 테스트 실행:")
    
    try:
        # 간단한 import 테스트
        sys.path.insert(0, str(Path(__file__).parent))
        
        import config
        print("✅ config 모듈 로드 성공")
        
        from src.controller import UnifiedTTSController
        print("✅ controller 모듈 로드 성공")
        
        from src.utils.text_processor import TextProcessor
        print("✅ text_processor 모듈 로드 성공")
        
        from src.utils.file_manager import FileManager
        print("✅ file_manager 모듈 로드 성공")
        
        # 간단한 기능 테스트
        controller = UnifiedTTSController()
        models = controller.get_supported_models()
        print(f"✅ 지원 모델 확인: {', '.join(models)}")
        
        print("\n🎉 모든 초기 테스트 통과!")
        return True
        
    except Exception as e:
        print(f"❌ 초기 테스트 실패: {e}")
        print("일부 의존성이 올바르게 설치되지 않았을 수 있습니다.")
        return False


def create_example_files():
    """예제 파일들을 생성합니다."""
    print("\n📝 예제 파일 생성:")
    
    # 예제 입력 파일
    input_dir = Path(__file__).parent / "data" / "input"
    input_dir.mkdir(parents=True, exist_ok=True)
    
    example_text = """안녕하세요! TTS Top5 프로젝트에 오신 것을 환영합니다.

이 프로그램을 사용하여 다양한 TTS 모델로 음성을 생성해보세요.

지원되는 모델:
- Coqui TTS
- Bark AI  
- VITS
- StyleTTS2
- Tortoise TTS

각 모델은 고유한 특성을 가지고 있어 다양한 용도로 활용할 수 있습니다."""

    example_file = input_dir / "welcome.txt"
    with open(example_file, 'w', encoding='utf-8') as f:
        f.write(example_text)
    
    print(f"✅ 예제 파일 생성: {example_file}")


def show_next_steps():
    """설치 후 다음 단계를 안내합니다."""
    print("\n" + "="*50)
    print("🎉 TTS Top5 설치가 완료되었습니다!")
    print("="*50)
    
    print("\n다음 단계:")
    print("1. 기본 사용법 테스트:")
    print('   python3 main.py "안녕하세요" --text')
    
    print("\n2. 예제 파일로 테스트:")
    print('   python3 main.py examples/sample_text.txt')
    
    print("\n3. 모든 모델로 비교 테스트:")
    print('   python3 main.py "테스트 텍스트" --text --all-models')
    
    print("\n4. 도움말 확인:")
    print('   python3 main.py --help')
    
    print("\n5. 테스트 실행:")
    print('   python3 run_tests.py')
    
    print("\n📚 자세한 사용법은 README.md를 참조하세요.")
    print("🐛 문제가 발생하면 GitHub Issues에 보고해주세요.")


def main():
    """메인 설치 함수"""
    print("🚀 TTS Top5 프로젝트 설치를 시작합니다...")
    print("="*50)
    
    # 기본 요구사항 확인
    if not check_python_version():
        return 1
    
    if not check_pip():
        return 1
    
    # 시스템 정보 확인
    check_system_requirements()
    
    # 의존성 설치
    if not install_requirements():
        print("\n❌ 의존성 설치에 실패했습니다.")
        return 1
    
    # 선택적 의존성 설치
    install_optional_dependencies()
    
    # 디렉토리 설정
    setup_directories()
    
    # 예제 파일 생성
    create_example_files()
    
    # 초기 테스트
    if not run_initial_test():
        print("\n⚠️  초기 테스트에서 문제가 발견되었습니다.")
        print("설치는 완료되었지만 일부 기능이 정상 작동하지 않을 수 있습니다.")
    
    # 완료 안내
    show_next_steps()
    
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  설치가 사용자에 의해 중단되었습니다.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ 예상치 못한 오류가 발생했습니다: {e}")
        print("GitHub Issues에 오류를 보고해주세요.")
        sys.exit(1)
