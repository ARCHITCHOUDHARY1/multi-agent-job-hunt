"""Verify ONNX model integrity inside the Docker container."""
import sys

try:
    print("1. Checking ONNX runtime...")
    import onnxruntime as ort
    print(f"   ✅ ONNX Runtime version: {ort.__version__}")
    
    print("\n2. Checking ONNX package...")
    import onnx
    print(f"   ✅ ONNX package version: {onnx.__version__}")
    
    print("\n3. Loading model with ONNX package...")
    model_path = "/root/.cache/chroma/onnx_models/all-MiniLM-L6-v2/onnx/model.onnx"
    model = onnx.load(model_path)
    print(f"   ✅ Model loaded successfully")
    print(f"   - IR version: {model.ir_version}")
    print(f"   - Producer: {model.producer_name}")
    print(f"   - Graph inputs: {len(model.graph.input)}")
    print(f"   - Graph outputs: {len(model.graph.output)}")
    
    print("\n4. Checking model with ONNX checker...")
    onnx.checker.check_model(model)
    print(f"   ✅ Model passed ONNX checker")
    
    print("\n5. Loading model with ONNX Runtime...")
    sess = ort.InferenceSession(model_path, providers=['CPUExecutionProvider'])
    print(f"   ✅ Inference session created")
    print(f"   - Input names: {[i.name for i in sess.get_inputs()]}")
    print(f"   - Output names: {[o.name for o in sess.get_outputs()]}")
    
    print("\n6. Testing model with dummy input...")
    import numpy as np
    # Create dummy input (batch_size=1, seq_len=10)
    input_ids = np.zeros((1, 10), dtype=np.int64)
    attention_mask = np.ones((1, 10), dtype=np.int64)
    
    outputs = sess.run(None, {
        'input_ids': input_ids,
        'attention_mask': attention_mask
    })
    print(f"   ✅ Model inference successful")
    print(f"   - Output shape: {outputs[0].shape}")
    
    print("\n✅ ALL CHECKS PASSED - Model is fully functional!")
    sys.exit(0)
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
