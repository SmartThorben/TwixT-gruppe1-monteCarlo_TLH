from .abstract_evaluation_function import EvaluationFunction


class NoEvaluation(EvaluationFunction):
    def __init__(self):
        super().__init__("No evaluation",None,{"func_param":"no params"})
    @property
    def name(self) -> str:
        return super().name

    @property
    def eval_params(self) -> dict:
        return super().eval_params

    def eval(self) -> int:
        return 1
