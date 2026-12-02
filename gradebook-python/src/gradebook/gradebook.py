class Student:
    def __init__(self, name, student_id, scores):
        self.name = name
        self.student_id = student_id
        self.scores = scores

    def add_score(self, student_score):
        """Add a valid score to the student's scores."""
        if not isinstance(student_score, (int, float)):
            raise ValueError("Score must be numeric")
        if student_score < 0 or student_score > 100:
            raise ValueError("Score must be between 0 and 100")

        self.scores.append(student_score)

    def average(self):
        """Mean of the recorded scores, or 0.0 when there are none."""
        if not self.scores:
            return 0.0
        return round(sum(self.scores) / len(self.scores), 2)
