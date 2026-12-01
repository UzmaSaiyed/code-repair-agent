from stats import average


def student_average(grades: dict[str, list[float]], name: str) -> float:
    return average(grades.get(name, []))