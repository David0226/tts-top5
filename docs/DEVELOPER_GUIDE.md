# TTS Top5 개발자 가이드

이 문서는 TTS Top5 프로젝트에 기여하고자 하는 개발자들을 위한 상세한 가이드입니다.

## 📋 목차

1. [프로젝트 구조](#프로젝트-구조)
2. [개발 환경 설정](#개발-환경-설정)
3. [아키텍처 개요](#아키텍처-개요)
4. [새로운 TTS 모델 추가](#새로운-tts-모델-추가)
5. [테스트 작성](#테스트-작성)
6. [코딩 표준](#코딩-표준)
7. [릴리스 프로세스](#릴리스-프로세스)

## 📁 프로젝트 구조

```
tts-top5/
├── main.py                 # 프로그램 진입점
├── config.py              # 전역 설정
├── requirements.txt       # 운영 의존성
├── requirements-dev.txt   # 개발 의존성
├── run_tests.py          # 테스트 실행 스크립트
├── install.py            # 설치 스크립트
├── src/                  # 메인 소스 코드
│   ├── __init__.py
│   ├── controller.py     # 통합 컨트롤러
│   ├── adapters/         # TTS 모델 어댑터
│   │   ├── __init__.py
│   │   ├── base_adapter.py      # 기본 어댑터 인터페이스
│   │   ├── coqui_adapter.py     # Coqui TTS 어댑터
│   │   ├── bark_adapter.py      # Bark AI 어댑터
│   │   ├── vits_adapter.py      # VITS 어댑터
│   │   ├── styletts2_adapter.py # StyleTTS2 어댑터
│   │   └── tortoise_adapter.py  # Tortoise TTS 어댑터
│   └── utils/            # 유틸리티 모듈
│       ├── __init__.py
│       ├── text_processor.py   # 텍스트 처리
│       └── file_manager.py     # 파일 관리
├── tests/                # 테스트 코드
│   ├── test_adapters.py
│   ├── test_controller.py
│   └── test_utils.py
├── examples/             # 예제 파일
├── data/                 # 데이터 디렉토리
│   ├── input/           # 입력 파일
│   └── output/          # 출력 파일
└── docs/                # 문서
    ├── 요구사항명세서.md
    ├── tts-top5-WBS.md
    └── DEVELOPER_GUIDE.md
```

## 🛠️ 개발 환경 설정

### 1. 저장소 클론 및 환경 설정

```bash
# 저장소 클론
git clone https://github.com/your-username/tts-top5.git
cd tts-top5

# 가상환경 생성 (권장)
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
# 또는
venv\Scripts\activate     # Windows

# 개발 의존성 설치
pip install -r requirements-dev.txt
```

### 2. 개발 도구 설정

```bash
# 코드 품질 검사 도구 설치
pip install flake8 black isort mypy

# Git 훅 설정 (선택사항)
pre-commit install
```

### 3. IDE 설정

**VS Code 권장 설정** (`.vscode/settings.json`):
```json
{
    "python.defaultInterpreterPath": "./venv/bin/python",
    "python.linting.enabled": true,
    "python.linting.flake8Enabled": true,
    "python.formatting.provider": "black",
    "python.formatting.blackArgs": ["--line-length", "88"],
    "python.sortImports.args": ["--profile", "black"]
}
```

## 🏗️ 아키텍처 개요

### 핵심 개념

1. **어댑터 패턴**: 각 TTS 모델을 통일된 인터페이스로 래핑
2. **팩토리 패턴**: 모델별 어댑터 생성 관리
3. **전략 패턴**: 런타임에 TTS 모델 선택
4. **의존성 주입**: 설정과 구현체 분리

### 클래스 다이어그램

```mermaid
classDiagram
    class BaseTTSAdapter {
        <<abstract>>
        +load_model() bool
        +generate_speech(text, output_path) bool
        +unload_model() void
        +get_model_info() dict
    }
    
    class CoquiTTSAdapter {
        +load_model() bool
        +generate_speech(text, output_path) bool
    }
    
    class UnifiedTTSController {
        -adapter_classes dict
        -loaded_adapters dict
        +load_model(model_name) bool
        +switch_model(model_name) bool
        +generate_speech(text, output_path) bool
    }
    
    BaseTTSAdapter <|-- CoquiTTSAdapter
    BaseTTSAdapter <|-- BarkTTSAdapter
    BaseTTSAdapter <|-- VITSAdapter
    BaseTTSAdapter <|-- StyleTTS2Adapter
    BaseTTSAdapter <|-- TortoiseTTSAdapter
    
    UnifiedTTSController o-- BaseTTSAdapter
```

### 데이터 흐름

```mermaid
graph TD
    A[main.py] --> B[TextProcessor]
    A --> C[UnifiedTTSController]
    A --> D[FileManager]
    
    B --> E[텍스트 전처리]
    E --> F[문장 분할]
    
    C --> G[모델 로드]
    G --> H[어댑터 선택]
    H --> I[음성 생성]
    
    I --> D
    D --> J[파일 저장]
    D --> K[메타데이터 저장]
```

## 🔧 새로운 TTS 모델 추가

새로운 TTS 모델을 추가하려면 다음 단계를 따르세요:

### 1. 어댑터 클래스 생성

`src/adapters/new_model_adapter.py` 파일을 생성하고 `BaseTTSAdapter`를 상속받습니다:

```python
from .base_adapter import BaseTTSAdapter
from typing import Dict, Any

class NewModelAdapter(BaseTTSAdapter):
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        # 모델별 초기화
    
    def load_model(self) -> bool:
        try:
            # 모델 로드 로직 구현
            self.model = load_your_model()
            self.is_loaded = True
            return True
        except Exception as e:
            self.logger.error(f"Failed to load model: {e}")
            return False
    
    def generate_speech(self, text: str, output_path: str) -> bool:
        if not self.is_loaded:
            return False
        
        try:
            # 음성 생성 로직 구현
            audio = self.model.synthesize(text)
            self._save_audio(audio, output_path)
            return True
        except Exception as e:
            self.logger.error(f"Failed to generate speech: {e}")
            return False
    
    def unload_model(self) -> None:
        if self.model is not None:
            del self.model
            self.model = None
            self.is_loaded = False
```

### 2. 설정 추가

`config.py`에 새 모델 설정을 추가합니다:

```python
# 새 모델 설정
NEW_MODEL_PARAM1 = "default_value"
NEW_MODEL_PARAM2 = 1.0

# 지원 모델 목록에 추가
SUPPORTED_MODELS = [
    "coqui", "bark", "vits", "styletts2", "tortoise", "new_model"
]

# 모델 설정 매핑에 추가
MODEL_CONFIGS = {
    # ... 기존 설정들 ...
    "new_model": {
        "param1": NEW_MODEL_PARAM1,
        "param2": NEW_MODEL_PARAM2,
    }
}
```

### 3. 컨트롤러에 등록

`src/controller.py`에서 새 어댑터를 등록합니다:

```python
from .adapters.new_model_adapter import NewModelAdapter

class UnifiedTTSController:
    def __init__(self):
        # ... 기존 코드 ...
        self.adapter_classes = {
            "coqui": CoquiTTSAdapter,
            "bark": BarkTTSAdapter,
            "vits": VITSAdapter,
            "styletts2": StyleTTS2Adapter,
            "tortoise": TortoiseTTSAdapter,
            "new_model": NewModelAdapter,  # 새 어댑터 추가
        }
```

### 4. 테스트 작성

`tests/test_new_model.py`를 생성하여 테스트를 작성합니다:

```python
import unittest
from src.adapters.new_model_adapter import NewModelAdapter
import config

class TestNewModelAdapter(unittest.TestCase):
    def setUp(self):
        self.config = config.MODEL_CONFIGS["new_model"]
        self.adapter = NewModelAdapter(self.config)
    
    def test_initialization(self):
        self.assertIsNotNone(self.adapter)
        self.assertEqual(self.adapter.config, self.config)
    
    def test_model_loading(self):
        # 모델 로드 테스트
        result = self.adapter.load_model()
        # 의존성에 따라 성공/실패 여부 확인
    
    # 추가 테스트 메서드들...
```

### 5. 문서 업데이트

- `README.md`에 새 모델 설명 추가
- `requirements.txt`에 필요한 의존성 추가
- 사용 예시 업데이트

## 🧪 테스트 작성

### 테스트 구조

```
tests/
├── test_adapters.py      # 어댑터 테스트
├── test_controller.py    # 컨트롤러 테스트
├── test_utils.py         # 유틸리티 테스트
└── test_integration.py   # 통합 테스트 (선택)
```

### 테스트 작성 가이드라인

1. **단위 테스트**: 각 클래스/메서드를 독립적으로 테스트
2. **모킹**: 외부 의존성(모델 로딩, 파일 I/O)은 모킹 사용
3. **엣지 케이스**: 오류 상황, 빈 입력, 잘못된 파라미터 등 테스트
4. **성능 테스트**: 큰 파일 처리, 메모리 사용량 등

### 테스트 예시

```python
import unittest
from unittest.mock import patch, MagicMock
import tempfile
import os

class TestTTSAdapter(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.test_text = "테스트 텍스트"
    
    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    @patch('src.adapters.some_adapter.SomeModel')
    def test_model_loading_success(self, mock_model):
        # 모델 로딩 성공 시나리오 테스트
        mock_model.return_value = MagicMock()
        adapter = SomeAdapter({})
        result = adapter.load_model()
        self.assertTrue(result)
    
    def test_speech_generation_with_invalid_path(self):
        # 잘못된 경로로 음성 생성 시도
        adapter = SomeAdapter({})
        result = adapter.generate_speech(
            self.test_text, "/invalid/path/output.wav"
        )
        # 구현에 따라 False 또는 예외 발생 예상
```

### 테스트 실행

```bash
# 모든 테스트 실행
python3 run_tests.py

# 특정 테스트 모듈 실행
python3 run_tests.py --module test_adapters

# 상세 출력으로 실행
python3 run_tests.py --verbose

# 커버리지 포함 실행 (coverage 설치 필요)
coverage run run_tests.py
coverage report
coverage html
```

## 📏 코딩 표준

### Python 스타일 가이드

- **PEP 8** 준수
- **Black** 포맷터 사용 (line-length: 88)
- **isort**로 import 정렬
- **flake8**로 린팅

### 네이밍 컨벤션

```python
# 클래스: PascalCase
class UnifiedTTSController:
    pass

# 함수/변수: snake_case
def generate_speech():
    model_name = "coqui"

# 상수: UPPER_SNAKE_CASE
DEFAULT_OUTPUT_FORMAT = "wav"

# 프라이빗 멤버: _underscore prefix
def _internal_method(self):
    pass
```

### 문서화

```python
def generate_speech(self, text: str, output_path: str) -> bool:
    """
    텍스트를 음성으로 변환합니다.
    
    Args:
        text: 변환할 텍스트
        output_path: 출력 파일 경로
        
    Returns:
        bool: 변환 성공 여부
        
    Raises:
        ValueError: 텍스트가 비어있는 경우
        IOError: 파일 저장 실패시
    """
    pass
```

### 타입 힌트

```python
from typing import Dict, List, Optional, Union

def process_config(config: Dict[str, Any]) -> Optional[List[str]]:
    pass
```

### 로깅

```python
import logging

class SomeClass:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def some_method(self):
        self.logger.info("Processing started")
        try:
            # 작업 수행
            self.logger.debug("Detailed operation info")
        except Exception as e:
            self.logger.error(f"Operation failed: {e}")
```

## 🚀 릴리스 프로세스

### 버전 관리

[Semantic Versioning](https://semver.org/) 사용:
- `MAJOR.MINOR.PATCH` (예: 1.2.3)
- MAJOR: 호환성 없는 API 변경
- MINOR: 하위 호환 기능 추가
- PATCH: 하위 호환 버그 수정

### 릴리스 체크리스트

1. **코드 품질 확인**
   ```bash
   flake8 src/
   black --check src/
   isort --check-only src/
   mypy src/
   ```

2. **테스트 실행**
   ```bash
   python3 run_tests.py
   ```

3. **문서 업데이트**
   - README.md
   - CHANGELOG.md
   - API 문서

4. **버전 업데이트**
   - `src/__init__.py`의 `__version__`
   - `setup.py` (있는 경우)

5. **태그 생성**
   ```bash
   git tag -a v1.2.3 -m "Release version 1.2.3"
   git push origin v1.2.3
   ```

### 브랜치 전략

- `main`: 안정적인 릴리스 브랜치
- `develop`: 개발 브랜치
- `feature/*`: 기능 개발 브랜치
- `hotfix/*`: 긴급 수정 브랜치

### Pull Request 가이드라인

1. **브랜치 생성**
   ```bash
   git checkout -b feature/new-tts-model
   ```

2. **커밋 메시지 컨벤션**
   ```
   feat: Add new TTS model adapter
   fix: Fix memory leak in audio processing
   docs: Update installation guide
   test: Add integration tests
   refactor: Improve error handling
   ```

3. **PR 템플릿**
   - 변경 사항 요약
   - 테스트 결과
   - 관련 이슈 링크
   - 리뷰어 지정

## 🔍 디버깅 가이드

### 일반적인 문제들

1. **모델 로딩 실패**
   - 의존성 확인
   - GPU 메모리 상태
   - 모델 파일 경로

2. **음성 생성 오류**
   - 입력 텍스트 검증
   - 출력 디렉토리 권한
   - 디스크 공간

3. **성능 문제**
   - 프로파일링 도구 사용
   - 메모리 사용량 모니터링
   - 병목 지점 식별

### 디버깅 도구

```python
# 성능 프로파일링
import cProfile
cProfile.run('your_function()', 'profile_output')

# 메모리 사용량 추적
import tracemalloc
tracemalloc.start()
# 코드 실행
current, peak = tracemalloc.get_traced_memory()
```

## 📞 지원 및 기여

### 기여 방법

1. **이슈 보고**: GitHub Issues 사용
2. **기능 제안**: Discussions 사용
3. **코드 기여**: Pull Request
4. **문서 개선**: Documentation PR

### 커뮤니티 가이드라인

- 친절하고 건설적인 피드백
- 다양성과 포용성 존중
- 명확하고 구체적인 소통

---

이 가이드가 TTS Top5 프로젝트 개발에 도움이 되기를 바랍니다. 추가 질문이나 제안이 있으시면 언제든 연락주세요!
