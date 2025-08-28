# TTS Top5 프로젝트 WBS (Work Breakdown Structure)

## 1. 프로젝트 개요
- **목표**: 한국어 지원 무료 TTS 모델 5개 통합 프로그램 개발
- **실행방식**: `python3 [text폴더경로] main.py` → 음성파일 생성
- **핵심가치**: 다양한 모델의 통일된 인터페이스 제공

## 2. 주요 단계별 작업 분해

### 2.1 프로젝트 설계 및 환경구축
- **2.1.1** 개발환경 설정
  - Python 환경 구성
  - 필수 라이브러리 의존성 정의
  - 프로젝트 구조 설계
- **2.1.2** 아키텍처 설계
  - 통합 인터페이스 설계
  - 모델별 어댑터 패턴 정의
  - 설정 파일 구조 설계

### 2.2 TTS 모델 개별 구현
- **2.2.1** Coqui TTS 구현
  - 한국어 모델 연동
  - 하드코딩 옵션 변수 정의: `COQUI_SPEED`, `COQUI_NOISE_FACTOR`, `COQUI_MODEL_NAME`
  - 기본값 설정 및 옵션 적용 로직 구현
- **2.2.2** Bark AI 구현
  - 다국어 지원 설정
  - 하드코딩 옵션 변수 정의: `BARK_SPEED`, `BARK_NOISE_LEVEL`, `BARK_SPEAKER`, `BARK_EMOTION`
  - 감정표현/배경소음 기본값 설정
- **2.2.3** VITS 구현
  - KSS 데이터셋 기반 모델 연동
  - 하드코딩 옵션 변수 정의: `VITS_SPEED`, `VITS_NOISE_SCALE`, `VITS_LENGTH_SCALE`
  - 길이/노이즈 스케일 기본값 설정
- **2.2.4** StyleTTS2 구현
  - 한국어 모델 설정
  - 하드코딩 옵션 변수 정의: `STYLE_SPEED`, `STYLE_WEIGHT`, `STYLE_NOISE_LEVEL`
  - 스타일/속도/감정 기본값 설정
- **2.2.5** Tortoise TTS 구현
  - 다국어 지원 설정
  - 하드코딩 옵션 변수 정의: `TORTOISE_SPEED`, `TORTOISE_QUALITY`, `TORTOISE_NOISE_LEVEL`
  - 보이스클론/품질 기본값 설정

### 2.3 통합 시스템 개발
- **2.3.1** 통합 컨트롤러 개발
  - UnifiedTTSController 클래스 구현
  - 모델 선택/로딩 로직 구현
  - 하드코딩된 옵션 변수 통합 관리
- **2.3.2** 모델별 설정 모듈
  - `config.py`: 모든 모델의 하드코딩 옵션 변수 중앙 관리
  - 모델별 상수 정의 (속도, 노이즈, 품질 등)
  - 기본값 및 범위 제한 설정
- **2.3.3** 어댑터 패턴 구현
  - 각 모델별 어댑터 클래스 생성
  - 하드코딩 옵션을 모델 API에 매핑
  - 표준화된 인터페이스 제공

### 2.4 메인 프로그램 개발
- **2.4.1** main.py 개발
  - 명령행 인자 처리
  - 텍스트 파일 읽기 로직
  - 모델 선택 및 실행 로직
- **2.4.2** 텍스트 처리 모듈
  - 다양한 텍스트 포맷 지원
  - 텍스트 전처리 기능
  - 인코딩 처리
- **2.4.3** 출력 파일 관리
  - 음성파일 저장 로직
  - 파일명 규칙 정의
  - 출력 디렉토리 관리

### 2.5 품질 보증 및 최적화
- **2.5.1** 테스트 시스템
  - 각 모델별 단위 테스트
  - 통합 테스트 시나리오
  - 성능 테스트
- **2.5.2** 오류 처리
  - 모델 로딩 실패 처리
  - 텍스트 처리 오류 처리
  - 파일 I/O 오류 처리
- **2.5.3** 성능 최적화
  - 모델 로딩 최적화
  - 메모리 사용량 최적화
  - 처리 속도 개선

### 2.6 문서화 및 배포
- **2.6.1** 사용자 문서 작성
  - README.md 작성
  - 설치 가이드
  - 사용법 가이드
- **2.6.2** 개발자 문서
  - API 문서
  - 코드 주석
  - 아키텍처 문서
- **2.6.3** 배포 준비
  - requirements.txt 작성
  - 설치 스크립트
  - 예제 파일 준비

## 3. 마일스톤

| 단계 | 완료 목표 | 주요 산출물 |
|------|-----------|-------------|
| Phase 1 | 환경구축 및 설계 완료 | 프로젝트 구조, 설계 문서 |
| Phase 2 | 개별 모델 구현 완료 | 5개 모델 어댑터 |
| Phase 3 | 통합 시스템 개발 완료 | 통합 컨트롤러, 공통 인터페이스 |
| Phase 4 | 메인 프로그램 개발 완료 | main.py, 텍스트 처리 모듈 |
| Phase 5 | 테스트 및 최적화 완료 | 테스트 수트, 성능 개선 |
| Phase 6 | 문서화 및 배포 준비 완료 | 사용자 가이드, 배포 패키지 |

## 4. 하드코딩 옵션 변수 정의

### 4.1 모델별 옵션 변수 매핑
```
# Coqui TTS
COQUI_SPEED = 1.0          # 속도 (0.5~2.0)
COQUI_NOISE_FACTOR = 0.005 # 노이즈 강도
COQUI_MODEL_NAME = "tts_models/ko/kss/vits"

# Bark AI  
BARK_SPEED = "normal"      # 속도 ("slow", "normal", "fast")
BARK_NOISE_LEVEL = 0.01    # 배경소음 레벨
BARK_SPEAKER = "v2/ko_speaker_1"
BARK_EMOTION = "neutral"   # 감정 ("neutral", "happy", "sad")

# VITS
VITS_SPEED = 1.0          # 속도 (0.5~2.0)
VITS_NOISE_SCALE = 0.667  # 노이즈 스케일
VITS_LENGTH_SCALE = 1.0   # 길이 스케일

# StyleTTS2
STYLE_SPEED = 1.0         # 속도 (0.5~2.0)
STYLE_WEIGHT = 1.0        # 스타일 가중치
STYLE_NOISE_LEVEL = 0.02  # 노이즈 레벨

# Tortoise TTS
TORTOISE_SPEED = "normal"     # 속도 ("very_fast", "fast", "normal", "slow")
TORTOISE_QUALITY = "standard" # 품질 ("ultra_fast", "fast", "standard", "high_quality")
TORTOISE_NOISE_LEVEL = 0.01   # 노이즈 레벨
```

## 5. 주요 기술적 고려사항
- **하드코딩 옵션 관리**: config.py를 통한 중앙집중식 옵션 변수 관리
- **모델 호환성**: 각 TTS 모델의 서로 다른 API를 어댑터 패턴으로 통일
- **한국어 최적화**: 한국어 특성에 맞는 전처리 및 후처리
- **성능 관리**: 대용량 모델 로딩 시간 최적화
- **확장성**: 새로운 모델 추가 시 옵션 변수만 추가하면 되는 구조
- **유지보수성**: 하드코딩된 옵션을 한 곳에서 관리하여 수정 용이
