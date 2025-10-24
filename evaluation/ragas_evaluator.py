from ragas import evaluate, EvaluationDataset
from config import settings
from ragas.metrics import (
    answer_relevancy,
    faithfulness,
    context_precision,
    context_recall,
    answer_correctness,
    answer_similarity,
)


class RAGASEvaluator:
    def __init__(self, dataset):
        """
        dataset: List[dict] với các key:
          - question: str
          - contexts: List[str]
          - answer: str
          - ground_truth: Optional[str]  # bắt buộc nếu dùng answer_correctness/similarity
        """
        self.available_metrics = [
            faithfulness,
            answer_relevancy,
            context_precision,
            context_recall,
            answer_correctness,  # cần ground_truth
            answer_similarity,  # cần ground_truth
        ]
        self.evaluation_dataset = EvaluationDataset.from_list(dataset)

        self.llm = settings.chat_model
        self.embeddings = settings.embedding_model

    def get_evaluation(self):
        return evaluate(
            dataset=self.evaluation_dataset,
            metrics=self.available_metrics,
            llm=self.llm,
            embeddings=self.embeddings,
        )
