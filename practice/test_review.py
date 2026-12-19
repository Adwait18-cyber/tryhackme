import unittest

from review import review


class ReviewTests(unittest.TestCase):
    def run_round(self, answers):
        output = []
        inputs = iter(answers)
        score = review(lambda _: next(inputs), output.append)
        return score, output

    def test_correct(self):
        score, output = self.run_round("bacbac")
        self.assertEqual(score, 6)
        self.assertIn("6/6", output[-1])

    def test_retry(self):
        score, output = self.run_round(["", "AB", " b ", *"ACBAC"])
        self.assertEqual(score, 6)
        self.assertEqual(output.count("Enter one letter."), 2)

    def test_feedback(self):
        score, output = self.run_round("AAAAAA")
        self.assertEqual(score, 2)
        self.assertEqual(output[-1], "Revisit questions 1, 3, 4, 6")
