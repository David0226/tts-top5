"""
TTS Top5 프로젝트 설정 파일
모든 TTS 모델의 하드코딩 옵션 변수를 중앙집중식으로 관리
"""

# Coqui TTS 설정
COQUI_SPEED = 1.0                    # 속도 (0.5~2.0)
COQUI_NOISE_FACTOR = 0.005           # 노이즈 강도
COQUI_MODEL_NAME = "tts_models/ko/kss/vits"

# Bark AI 설정
BARK_SPEED = "normal"                # 속도 ("slow", "normal", "fast")
BARK_NOISE_LEVEL = 0.01              # 배경소음 레벨
BARK_SPEAKER = "v2/ko_speaker_1"
BARK_EMOTION = "neutral"             # 감정 ("neutral", "happy", "sad")

# VITS 설정
VITS_SPEED = 1.0                     # 속도 (0.5~2.0)
VITS_NOISE_SCALE = 0.667             # 노이즈 스케일
VITS_LENGTH_SCALE = 1.0              # 길이 스케일

# StyleTTS2 설정
STYLE_SPEED = 1.0                    # 속도 (0.5~2.0)
STYLE_WEIGHT = 1.0                   # 스타일 가중치
STYLE_NOISE_LEVEL = 0.02             # 노이즈 레벨

# Tortoise TTS 설정
TORTOISE_SPEED = "normal"            # 속도 ("very_fast", "fast", "normal", "slow")
TORTOISE_QUALITY = "standard"        # 품질 ("ultra_fast", "fast", "standard", "high_quality")
TORTOISE_NOISE_LEVEL = 0.01          # 노이즈 레벨

# 공통 설정
DEFAULT_OUTPUT_FORMAT = "wav"        # 출력 포맷
DEFAULT_SAMPLE_RATE = 22050          # 샘플레이트
DEFAULT_OUTPUT_DIR = "data/output"   # 출력 디렉토리

# 지원되는 TTS 모델 목록
SUPPORTED_MODELS = [
    "coqui",
    "bark",
    "vits", 
    "styletts2",
    "tortoise"
]

# 모델별 설정 매핑
MODEL_CONFIGS = {
    "coqui": {
        "speed": COQUI_SPEED,
        "noise_factor": COQUI_NOISE_FACTOR,
        "model_name": COQUI_MODEL_NAME
    },
    "bark": {
        "speed": BARK_SPEED,
        "noise_level": BARK_NOISE_LEVEL,
        "speaker": BARK_SPEAKER,
        "emotion": BARK_EMOTION
    },
    "vits": {
        "speed": VITS_SPEED,
        "noise_scale": VITS_NOISE_SCALE,
        "length_scale": VITS_LENGTH_SCALE
    },
    "styletts2": {
        "speed": STYLE_SPEED,
        "weight": STYLE_WEIGHT,
        "noise_level": STYLE_NOISE_LEVEL
    },
    "tortoise": {
        "speed": TORTOISE_SPEED,
        "quality": TORTOISE_QUALITY,
        "noise_level": TORTOISE_NOISE_LEVEL
    }
}
