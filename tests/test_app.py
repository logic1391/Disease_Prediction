"""Route tests. Run with:  python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import app  # noqa: E402
from diseases import DISEASES  # noqa: E402


def as_form(values):
    return {k: str(v) for k, v in values.items()}


class PageTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_pages_render(self):
        for path in ["/", "/diabetes", "/heart", "/parkinsons"]:
            with self.subTest(path=path):
                r = self.client.get(path)
                self.assertEqual(r.status_code, 200)
                self.assertIn(b"not a diagnosis", r.data)

    def test_sample_prefills_form(self):
        r = self.client.get("/diabetes?sample=high")
        self.assertIn(b'name="Glucose" type="number"', r.data)
        self.assertIn(b'value="197"', r.data)

    def test_unknown_page_is_404(self):
        self.assertEqual(self.client.get("/nope").status_code, 404)


class FormPostTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_samples_give_expected_results(self):
        for slug, d in DISEASES.items():
            for kind, flagged in (("low", False), ("high", True)):
                with self.subTest(slug=slug, kind=kind):
                    r = self.client.post(d["endpoint"], data=as_form(d["samples"][kind]))
                    self.assertEqual(r.status_code, 200)
                    label = d["positive"] if flagged else d["negative"]
                    self.assertIn(label.encode(), r.data)

    def test_heart_shows_probability(self):
        d = DISEASES["heart"]
        r = self.client.post(d["endpoint"], data=as_form(d["samples"]["high"]))
        self.assertIn(b"estimated probability of heart disease", r.data)
        self.assertIn(b"93", r.data)

    def test_empty_form_is_rejected(self):
        for slug, d in DISEASES.items():
            with self.subTest(slug=slug):
                r = self.client.post(d["endpoint"], data={})
                self.assertEqual(r.status_code, 400)
                self.assertIn(b"Please fill in every field", r.data)

    def test_bad_values_are_rejected_and_kept(self):
        d = DISEASES["diabetes"]
        data = as_form(d["samples"]["high"])
        data["Glucose"] = "abc"
        data["BMI"] = "900"
        r = self.client.post(d["endpoint"], data=data)
        self.assertEqual(r.status_code, 400)
        self.assertIn(b"is not a number", r.data)
        self.assertIn(b"must be between 0 and 80", r.data)
        self.assertIn(b'value="abc"', r.data)
        self.assertIn(b'aria-invalid="true"', r.data)

    def test_non_finite_and_invalid_choice_rejected(self):
        d = DISEASES["heart"]
        for field, value in (("chol", "inf"), ("chol", "nan"), ("sex", "0.5")):
            with self.subTest(value=value):
                data = as_form(d["samples"]["low"])
                data[field] = value
                self.assertEqual(self.client.post(d["endpoint"], data=data).status_code, 400)


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_json_prediction(self):
        r = self.client.post("/api/predict/heart", json=DISEASES["heart"]["samples"]["high"])
        self.assertEqual(r.status_code, 200)
        body = r.get_json()
        self.assertTrue(body["positive"])
        self.assertAlmostEqual(body["probability"], 0.9255, places=3)
        self.assertIsNone(body["decision_score"])

    def test_svm_reports_decision_score_not_probability(self):
        for slug in ("diabetes", "parkinsons"):
            with self.subTest(slug=slug):
                r = self.client.post(f"/api/predict/{slug}", json=DISEASES[slug]["samples"]["low"])
                body = r.get_json()
                self.assertEqual(r.status_code, 200)
                self.assertFalse(body["positive"])
                self.assertIsNone(body["probability"])
                self.assertLess(body["decision_score"], 0)

    def test_form_encoded_api(self):
        d = DISEASES["diabetes"]
        r = self.client.post("/api/predict/diabetes", data=as_form(d["samples"]["high"]))
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.get_json()["positive"])

    def test_api_validation_errors(self):
        r = self.client.post("/api/predict/diabetes", json={"Glucose": "x"})
        self.assertEqual(r.status_code, 400)
        body = r.get_json()
        self.assertIn("Glucose", body["fields"])
        self.assertEqual(len(body["fields"]), 8)

    def test_api_rejects_non_object_json(self):
        r = self.client.post("/api/predict/diabetes", json=[1, 2, 3])
        self.assertEqual(r.status_code, 400)

    def test_api_unknown_disease(self):
        r = self.client.post("/api/predict/flu", json={})
        self.assertEqual(r.status_code, 404)
        self.assertIn("error", r.get_json())

    def test_api_diseases(self):
        body = self.client.get("/api/diseases").get_json()
        self.assertEqual(len(body["parkinsons"]["fields"]), 22)
        self.assertEqual(body["heart"]["output"], "probability")


if __name__ == "__main__":
    unittest.main()
