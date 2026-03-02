import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from main import convert_word_to_pdf_temp, filter_files_outside_dir, find_input_files


class FindInputFilesTests(unittest.TestCase):
    def test_find_input_files_includes_pdf_doc_docx_by_default(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.pdf").write_text("x", encoding="utf-8")
            (root / "b.doc").write_text("x", encoding="utf-8")
            (root / "c.docx").write_text("x", encoding="utf-8")
            (root / "skip.txt").write_text("x", encoding="utf-8")

            found = find_input_files(root)
            self.assertEqual([path.name for path in found], ["a.pdf", "b.doc", "c.docx"])

    def test_find_input_files_only_docs_omits_pdf(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.pdf").write_text("x", encoding="utf-8")
            (root / "b.doc").write_text("x", encoding="utf-8")
            (root / "c.docx").write_text("x", encoding="utf-8")

            found = find_input_files(root, only_docs=True)
            self.assertEqual([path.name for path in found], ["b.doc", "c.docx"])


class ConversionErrorTests(unittest.TestCase):
    def test_missing_libreoffice_error_has_actionable_hint(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with patch("main.resolve_office_converter", return_value=None):
                with self.assertRaises(RuntimeError) as ctx:
                    convert_word_to_pdf_temp(Path("dummy.docx"), Path(tmp))

        self.assertIn("--office-bin", str(ctx.exception))


class ExcludeOutputDirTests(unittest.TestCase):
    def test_filter_files_outside_dir_excludes_nested_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            input_pdf = root / "resources" / "a.pdf"
            nested_output_pdf = root / "resources" / "output" / "b.pdf"
            input_pdf.parent.mkdir(parents=True, exist_ok=True)
            nested_output_pdf.parent.mkdir(parents=True, exist_ok=True)
            input_pdf.write_text("x", encoding="utf-8")
            nested_output_pdf.write_text("x", encoding="utf-8")

            files = [input_pdf, nested_output_pdf]
            filtered = filter_files_outside_dir(files, excluded_dir=root / "resources" / "output")
            self.assertEqual(filtered, [input_pdf])


if __name__ == "__main__":
    unittest.main()
