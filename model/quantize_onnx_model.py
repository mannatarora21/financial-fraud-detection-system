from onnxruntime.quantization import quantize_dynamic, QuantType
from Feature_Generation import ROOT


def optimize():
    quantize_dynamic(
        str(ROOT / "model/payments.onnx"),
        str(ROOT / "app/payments.onnx"),
        weight_type=QuantType.QUInt8,
    )


if __name__ == "__main__":
    optimize()
