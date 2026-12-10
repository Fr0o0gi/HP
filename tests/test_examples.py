"""Проверка трёх предметных примеров из задания."""

from pathlib import Path
from xml.etree import ElementTree as ET

from configlang.parser import parse_config
from configlang.xml_writer import to_xml

EXAMPLES_DIR = Path(__file__).parents[1] / "examples"


def test_all_domain_examples_are_valid():
    """Проверяет разбор и XML-сериализацию каждого примера."""
    example_paths = sorted(EXAMPLES_DIR.glob("*.conf"))
    assert len(example_paths) == 3
    for example_path in example_paths:
        source = example_path.read_text(encoding="utf-8")
        values = parse_config(source)
        assert ET.fromstring(to_xml(values)).tag == "configuration"
