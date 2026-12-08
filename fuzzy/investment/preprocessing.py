from sklearn.base import BaseEstimator,TransformerMixin
from engine import clean,cleaner,features

class Prepare(TransformerMixin,BaseEstimator):
    def __init__(self, hybrid=True):
        self.hybrid=hybrid
    def fit(self,X,y=None):
        self.params_=cleaner(X)
        return self
    def transform(self,X):
        return features(clean(X,self.params_),self.hybrid)
