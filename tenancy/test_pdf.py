"""Uji dependensi pembuatan PDF server-side."""

from django.test import SimpleTestCase

from weasyprint import HTML


class PdfRenderingTests(SimpleTestCase):
    def test_weasyprint_renders_pdf(self):
        pdf = HTML(string="<p>Halo MP Mushroom</p>").write_pdf()
        self.assertTrue(pdf.startswith(b"%PDF"))
