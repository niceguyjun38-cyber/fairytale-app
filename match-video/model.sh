#!/bin/sh
# 음성 모델(약 400MB)을 한 번만 받는다
cd "$(dirname "$0")" && mkdir -p models/supertonic-3/onnx models/supertonic-3/voice_styles && cd models/supertonic-3
R=https://huggingface.co/Supertone/supertonic-3/resolve/724fb5abbf5502583fb520898d45929e62f02c0b
for f in config.json onnx/duration_predictor.onnx onnx/text_encoder.onnx onnx/vector_estimator.onnx onnx/vocoder.onnx onnx/tts.json onnx/unicode_indexer.json voice_styles/M1.json voice_styles/M2.json voice_styles/M3.json voice_styles/M4.json voice_styles/M5.json voice_styles/F1.json voice_styles/F2.json voice_styles/F3.json voice_styles/F4.json voice_styles/F5.json; do echo $f; done |
  xargs -P 6 -I{} sh -c '[ -s {} ] || curl -sSfL --retry 3 -o {}.part '$R'/{} && { [ -s {} ] || mv {}.part {}; }'
