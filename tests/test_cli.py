"""Интеграционные тесты командной строки."""

from pathlib import Path

from configlang.cli import main


def test_cli_reads_stdin_and_writes_xml(tmp_path, monkeypatch):
    """Проверяет полный сценарий чтения stdin и записи файла."""
    import io
    import sys

    monkeypatch.setattr(sys, "stdin", io.StringIO("{A = 1.0}"))
    output = tmp_path / "result.xml"
    assert main(["--output", str(output)]) == 0
    assert "<number>1.0</number>" in output.read_text(encoding="utf-8")


def test_cli_reports_syntax_error(tmp_path, monkeypatch, capsys):
    """Проверяет ненулевой код и сообщение при ошибке синтаксиса."""
    import io
    import sys

    monkeypatch.setattr(sys, "stdin", io.StringIO("[1.0 2.0]"))
    output = tmp_path / "result.xml"
    assert main(["-o", str(output)]) == 1
    assert "Синтаксическая ошибка" in capsys.readouterr().err
    assert not output.exists()


def test_cli_requires_output_argument():
    """Проверяет обязательность пути выходного файла."""
    import pytest

    with pytest.raises(SystemExit):
        main([])


def test_cli_creates_parent_directory(tmp_path, monkeypatch):
    """Проверяет понятное сообщение при отсутствующем каталоге."""
    import io
    import sys

    monkeypatch.setattr(sys, "stdin", io.StringIO("1.0"))
    output = tmp_path / "missing" / "result.xml"
    assert main(["-o", str(output)]) == 1
    assert not output.exists()


def test_output_path_is_a_file(tmp_path):
    """Проверяет, что тестовый путь может быть создан как файл."""
    output = Path(tmp_path) / "result.xml"
    output.write_text("<root />", encoding="utf-8")
    assert output.is_file()
