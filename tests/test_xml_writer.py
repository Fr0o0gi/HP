"""Тесты XML-сериализатора."""

from decimal import Decimal
from xml.etree import ElementTree as ET

import pytest

from configlang.xml_writer import to_xml


def test_scalar_values_are_serialized():
    """Проверяет сериализацию чисел и строк."""
    xml_text = to_xml([Decimal("1.5"), "hello"])
    root = ET.fromstring(xml_text)
    assert root.findtext("./item/number") == "1.5"
    assert root.findtext("./item/string") == "hello"


def test_array_is_serialized():
    """Проверяет сериализацию элементов массива."""
    xml_text = to_xml([[Decimal("1.0"), "x"]])
    root = ET.fromstring(xml_text)
    assert len(root.findall("./item/array/item")) == 2


def test_dictionary_is_serialized():
    """Проверяет сериализацию словаря и имён ключей."""
    xml_text = to_xml([{"HOST": "localhost"}])
    root = ET.fromstring(xml_text)
    entry = root.find("./item/object/entry")
    assert entry is not None
    assert entry.attrib["name"] == "HOST"
    assert entry.findtext("string") == "localhost"


def test_nested_structures_are_serialized():
    """Проверяет сериализацию вложенных словарей и массивов."""
    values = [{"A": [Decimal("2.0"), {"B": "nested"}]}]
    root = ET.fromstring(to_xml(values))
    assert root.findtext(".//entry[@name='B']/string") == "nested"


def test_empty_document_is_valid_xml():
    """Проверяет сериализацию пустого документа."""
    assert ET.fromstring(to_xml([])).tag == "configuration"


def test_unsupported_value_type_fails():
    """Проверяет отказ от неподдерживаемого типа Python."""
    with pytest.raises(TypeError, match="Неподдерживаемый тип"):
        to_xml([object()])
