from src.scoring.instruction_following import score
from src.scoring.hallucination import score as hallucination
from src.statistics.agreement import cohen_kappa

def test_instruction_json_and_keywords():
    result=score('{"colors":["red"]}', {'json_output':True,'required_keywords':['red']})
    assert result['instruction_pass']

def test_grounded_answer_is_not_hallucinated():
    assert not hallucination('Canberra is the capital of Australia.', 'Canberra is the capital of Australia.')['hallucinated']

def test_perfect_agreement():
    assert cohen_kappa([True, False], [True, False]) == 1.0
