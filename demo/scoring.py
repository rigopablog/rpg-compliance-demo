"""Explainable fixture score via own rules engine. Human decides, no auto action."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from engine import evaluate
def score_case(c):
    return evaluate(c)
