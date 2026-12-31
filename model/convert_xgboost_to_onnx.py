import joblib, onnx
from onnxmltools import convert_xgboost
from onnxmltools.convert.common.data_types import FloatTensorType
from Feature_Generation import ROOT


def export():
    learner = joblib.load(ROOT / "xgb_model.pkl")
    graph = convert_xgboost(
        learner, initial_types=[("payments", FloatTensorType([None, 204]))]
    )
    if not any(x.domain == "" for x in graph.opset_import):
        graph.opset_import.add(domain="", version=15)
    onnx.checker.check_model(graph)
    onnx.save(graph, ROOT / "model/payments.onnx")


if __name__ == "__main__":
    export()
