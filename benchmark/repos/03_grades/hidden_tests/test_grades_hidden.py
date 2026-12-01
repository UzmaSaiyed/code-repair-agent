from grades import student_average
from stats import average


def test_empty_grade_list_gives_zero():
    assert student_average({"meera": []}, "meera") == 0.0


def test_no_students_at_all():
    assert student_average({}, "kiran") == 0.0


def test_average_still_works():
    assert average([1.5, 2.5]) == 2.0
    assert average([]) == 0.0