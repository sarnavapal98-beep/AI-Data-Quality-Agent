"""Run once to check that the Gemini key works:  python try_gemini.py"""

from src.llm import ask_gemini, get_model_name

print("Model:", get_model_name())
print(ask_gemini("Reply with exactly one short sentence: say hello to a data-science student."))