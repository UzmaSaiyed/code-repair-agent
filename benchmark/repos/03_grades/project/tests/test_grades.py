from grades import student_average


def test_average_of_two_grades():
    assert student_average({"asha": [80, 90]}, "asha") == 85.0


def test_student_without_grades_gets_zero():
    assert student_average({"asha": [80]}, "ravi") == 0.0