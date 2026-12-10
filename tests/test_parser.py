"""Тесты грамматики и вычисления значений."""

from decimal import Decimal

import pytest

from configlang.parser import (
    ConfigEvaluationError,
    ConfigSyntaxError,
    parse_config,
)


def test_decimal_number_is_parsed():
    """Проверяет десятичный числовой литерал."""
    assert parse_config("12.5") == [Decimal("12.5")]


def test_signed_decimal_number_is_parsed():
    """Проверяет знак у десятичного числа."""
    assert parse_config("-2.75") == [Decimal("-2.75")]


def test_string_is_parsed():
    """Проверяет строку в одинарных кавычках."""
    assert parse_config("'hello'") == ["hello"]


def test_line_comment_is_ignored():
    """Проверяет игнорирование однострочного комментария."""
    assert parse_config("! comment\n1.0") == [Decimal("1.0")]


def test_block_comment_is_ignored():
    """Проверяет игнорирование многострочного комментария."""
    source = "<!-- hidden\ntext --> 2.0"
    assert parse_config(source) == [Decimal("2.0")]


def test_empty_array_is_parsed():
    """Проверяет пустой массив."""
    assert parse_config("[]") == [[]]


def test_array_is_parsed():
    """Проверяет массив с разделителями-точками с запятой."""
    source = "[1.0; 'two'; 3.0]"
    assert parse_config(source) == [
        [Decimal("1.0"), "two", Decimal("3.0")]
    ]


def test_empty_dictionary_is_parsed():
    """Проверяет пустой словарь."""
    assert parse_config("{}") == [{}]


def test_dictionary_is_parsed():
    """Проверяет пары ключ-значение."""
    assert parse_config("{A = 1.0 B = 'x'}") == [
        {"A": Decimal("1.0"), "B": "x"}
    ]


def test_nested_values_are_parsed():
    """Проверяет произвольное сочетание вложенных структур."""
    source = "{A = [1.0; {B = 'nested'}]}"
    expected = [{"A": [Decimal("1.0"), {"B": "nested"}]}]
    assert parse_config(source) == expected


def test_constant_can_be_used_later():
    """Проверяет объявление и последующее использование константы."""
    source = "var BASE 10.0; |BASE + 2|"
    assert parse_config(source) == [Decimal("12")]


def test_constant_is_not_emitted():
    """Проверяет отсутствие объявления константы в выходных значениях."""
    assert parse_config("var A 1.0; 2.0") == [Decimal("2.0")]


def test_expression_precedence():
    """Проверяет приоритет умножения над сложением."""
    assert parse_config("|2 + 3 * 4|") == [Decimal("14")]


def test_expression_parentheses():
    """Проверяет скобки в инфиксном выражении."""
    assert parse_config("|(2 + 3) * 4|") == [Decimal("20")]


def test_sort_array_expression():
    """Проверяет сортировку массива чисел."""
    source = "|sort([3.0; 1.0; 2.0])|"
    assert parse_config(source) == [
        [Decimal("1.0"), Decimal("2.0"), Decimal("3.0")]
    ]


def test_sort_constant_expression():
    """Проверяет сортировку массива из константы."""
    source = "var ITEMS [3.0; 1.0]; |sort(ITEMS)|"
    assert parse_config(source) == [
        [Decimal("1.0"), Decimal("3.0")]
    ]


def test_unknown_constant_fails():
    """Проверяет диагностирование неизвестной константы."""
    with pytest.raises(ConfigEvaluationError, match="Неизвестная"):
        parse_config("|MISSING + 1|")


def test_duplicate_constant_fails():
    """Проверяет запрет повторного объявления константы."""
    source = "var A 1.0; var A 2.0;"
    with pytest.raises(ConfigEvaluationError, match="уже объявлена"):
        parse_config(source)


def test_duplicate_dictionary_key_fails():
    """Проверяет запрет повторяющихся ключей словаря."""
    with pytest.raises(ConfigEvaluationError, match="Повторяющийся"):
        parse_config("{A = 1.0 A = 2.0}")


def test_sort_rejects_non_numeric_array():
    """Проверяет типовую ошибку функции сортировки."""
    with pytest.raises(ConfigEvaluationError, match="только массивы"):
        parse_config("|sort(['a'; 'b'])|")


def test_integer_outside_expression_fails():
    """Проверяет, что целые числа вне выражений запрещены."""
    with pytest.raises(ConfigSyntaxError):
        parse_config("42")


def test_lowercase_identifier_fails():
    """Проверяет ограничение имён заглавными латинскими буквами."""
    with pytest.raises(ConfigSyntaxError):
        parse_config("{lower = 1.0}")


def test_missing_array_separator_fails():
    """Проверяет обязательность разделителя элементов массива."""
    with pytest.raises(ConfigSyntaxError):
        parse_config("[1.0 2.0]")


def test_missing_dictionary_value_fails():
    """Проверяет обязательность значения в паре словаря."""
    with pytest.raises(ConfigSyntaxError):
        parse_config("{A = }")


def test_missing_block_comment_end_fails():
    """Проверяет закрывающий маркер блочного комментария."""
    with pytest.raises(ConfigSyntaxError):
        parse_config("<!-- unfinished")
