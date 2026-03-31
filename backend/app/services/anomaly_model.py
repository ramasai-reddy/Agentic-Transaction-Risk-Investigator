from sklearn.ensemble import IsolationForest
import pandas as pd

class AnomalyDetector:
    def __init__(self):
        self.model = IsolationForest(
            n_estimators=100,
            contamination=0.02,
            random_state=42
        )

    def fit_predict(self, X: pd.DataFrame):
        preds = self.model.fit_predict(X)
        scores = self.model.decision_function(X)

        # Lower score = more anomalous
        return preds, scores

        