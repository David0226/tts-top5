# TTS Top5 프로젝트

한국어 지원 무료 TTS 모델 5개를 통합한 음성 합성 프로그램

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Platform](https://img.shields.io/badge/platform-windows%20%7C%20macOS%20%7C%20linux-lightgrey.svg)

## 📝 프로젝트 개요

TTS Top5는 다양한 오픈소스 TTS(Text-to-Speech) 모델을 하나의 통일된 인터페이스로 제공하는 프로그램입니다. 단일 명령어로 여러 TTS 모델의 음성 합성 결과를 비교하고 활용할 수 있습니다.

### ✨ 주요 특징

- **5개 TTS 모델 통합**: Coqui TTS, Bark AI, VITS, StyleTTS2, Tortoise TTS
- **한국어 최적화**: 한국어 텍스트 전처리 및 발음 최적화
- **통일된 인터페이스**: 모든 모델을 동일한 방식으로 사용
- **배치 처리**: 여러 텍스트 파일 동시 처리
- **설정 커스터마이징**: 모델별 세부 설정 조정 가능
- **품질 보증**: 포괄적인 테스트 시스템

## 🚀 빠른 시작

### 설치

1. **저장소 클론**
```bash
git clone https://github.com/your-username/tts-top5.git
cd tts-top5
```

2. **의존성 설치**
```bash
pip install -r requirements.txt
```

### 기본 사용법

```bash
# 기본 사용 (Coqui TTS)
python3 main.py "안녕하세요, 반갑습니다!" --text

# 특정 모델 사용
python3 main.py "안녕하세요" --text --model bark

# 모든 모델로 생성
python3 main.py "안녕하세요" --text --all-models

# 텍스트 파일 처리
python3 main.py examples/sample_text.txt

# 폴더 내 모든 텍스트 파일 처리
python3 main.py data/input/
```

## 📚 상세 사용법

### 명령행 옵션

```
사용법: python3 main.py [입력경로] [옵션]

필수 인자:
  input_path            입력 텍스트 파일/폴더 경로 또는 직접 텍스트

선택 옵션:
  --model, -m MODEL     사용할 TTS 모델 (기본값: coqui)
                        선택 가능: coqui, bark, vits, styletts2, tortoise
  --all-models, -a      모든 지원되는 모델로 음성 생성
  --output, -o DIR      출력 디렉토리 (기본값: data/output)
  --format, -f FORMAT   출력 파일 포맷 (기본값: wav)
                        선택 가능: wav, mp3, flac
  --text, -t           입력을 직접 텍스트로 처리
  --prefix, -p PREFIX   출력 파일명 접두사 (기본값: output)
  --max-length LENGTH   최대 문장 길이 (기본값: 500)
  --verbose, -v         상세한 로그 출력
  --list-models         지원되는 모델 목록 출력
  --dry-run            실제 생성 없이 처리 과정만 확인
```

### 사용 예시

1. **간단한 텍스트 변환**
```bash
python3 main.py "오늘 날씨가 좋네요." --text
```

2. **여러 모델 비교**
```bash
python3 main.py "안녕하세요" --text --all-models --output comparison/
```

3. **긴 텍스트 파일 처리**
```bash
python3 main.py documents/speech.txt --model styletts2 --format mp3
```

4. **배치 처리**
```bash
python3 main.py data/input/ --all-models --prefix batch_
```

## 🎯 지원 모델

### 1. Coqui TTS
- **특징**: 빠른 처리 속도, 안정적인 품질
- **장점**: 실시간 처리 가능, 다양한 언어 지원
- **용도**: 일반적인 음성 합성, 실시간 애플리케이션

### 2. Bark AI
- **특징**: 감정 표현, 배경음 효과
- **장점**: 자연스러운 억양, 다양한 화자
- **용도**: 창의적 콘텐츠, 감정이 중요한 음성

### 3. VITS
- **특징**: 고품질 한국어 음성
- **장점**: KSS 데이터셋 기반, 명확한 발음
- **용도**: 한국어 전용 애플리케이션

### 4. StyleTTS2
- **특징**: 스타일 제어 가능
- **장점**: 음성 스타일 커스터마이징
- **용도**: 브랜드 음성, 특별한 스타일 요구사항

### 5. Tortoise TTS
- **특징**: 최고 품질, 보이스 클로닝
- **장점**: 매우 자연스러운 음성
- **용도**: 고품질이 중요한 프로젝트

## ⚙️ 설정 커스터마이징

`config.py` 파일을 수정하여 각 모델의 설정을 조정할 수 있습니다:

```python
# Coqui TTS 설정
COQUI_SPEED = 1.0              # 속도 조정
COQUI_NOISE_FACTOR = 0.005     # 노이즈 강도

# Bark AI 설정
BARK_EMOTION = "happy"         # 감정 설정
BARK_SPEAKER = "v2/ko_speaker_2"  # 화자 변경

# 기타 모델별 세부 설정...
```

## 🧪 테스트

### 전체 테스트 실행
```bash
python3 run_tests.py
```

### 특정 모듈 테스트
```bash
python3 run_tests.py --module test_adapters
```

### 의존성 확인
```bash
python3 run_tests.py --check-deps
```

### 테스트 보고서 생성
```bash
python3 run_tests.py --report
```

## 📁 프로젝트 구조

```
tts-top5/
├── main.py                 # 메인 프로그램
├── config.py              # 설정 파일
├── requirements.txt       # 의존성 목록
├── run_tests.py          # 테스트 실행 스크립트
├── src/                  # 소스 코드
│   ├── __init__.py
│   ├── controller.py     # 통합 컨트롤러
│   ├── adapters/         # TTS 모델 어댑터
│   │   ├── base_adapter.py
│   │   ├── coqui_adapter.py
│   │   ├── bark_adapter.py
│   │   ├── vits_adapter.py
│   │   ├── styletts2_adapter.py
│   │   └── tortoise_adapter.py
│   └── utils/            # 유틸리티
│       ├── text_processor.py
│       └── file_manager.py
├── tests/                # 테스트 코드
│   ├── test_adapters.py
│   ├── test_controller.py
│   └── test_utils.py
├── examples/             # 예제 파일
│   ├── sample_text.txt
│   └── short_text.txt
├── data/                 # 데이터 디렉토리
│   ├── input/           # 입력 파일
│   └── output/          # 출력 파일
└── docs/                # 문서
    ├── 요구사항명세서.md
    └── tts-top5-WBS.md
```

## 🔧 문제 해결

### 일반적인 문제

1. **모델 로딩 실패**
   - GPU 메모리 부족: `--model` 옵션으로 단일 모델만 사용
   - 의존성 누락: `pip install -r requirements.txt` 재실행

2. **음성 품질 문제**
   - 긴 텍스트: `--max-length` 옵션으로 문장 길이 조정
   - 특수문자: 텍스트 전처리 과정에서 자동 처리됨

3. **성능 최적화**
   - GPU 사용: CUDA 지원 PyTorch 설치
   - 메모리 관리: 사용 후 모델 자동 언로드

### 로그 확인

상세한 로그는 `tts_top5.log` 파일에서 확인할 수 있습니다:

```bash
tail -f tts_top5.log
```

## 🤝 기여하기

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### 개발 환경 설정

```bash
# 개발용 의존성 설치
pip install -r requirements-dev.txt

# 테스트 실행
python3 run_tests.py

# 코드 스타일 검사
flake8 src/
```

## 📄 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다. 자세한 내용은 `LICENSE` 파일을 참조하세요.

## 🙏 감사의 말

- [Coqui TTS](https://github.com/coqui-ai/TTS) - 오픈소스 TTS 엔진
- [Bark](https://github.com/suno-ai/bark) - AI 음성 합성 모델
- [VITS](https://github.com/jaywalnut310/vits) - 고품질 TTS 모델
- [StyleTTS2](https://github.com/yl4579/StyleTTS2) - 스타일 제어 TTS
- [Tortoise TTS](https://github.com/neonbjb/tortoise-tts) - 고품질 보이스 클로닝

## 📞 지원

문제가 발생하거나 질문이 있으시면:

- [Issues](https://github.com/your-username/tts-top5/issues)에 문제 보고
- [Discussions](https://github.com/your-username/tts-top5/discussions)에서 토론
- 이메일: your-email@example.com

---

**TTS Top5** - 모든 사람을 위한 음성 합성 🎵
