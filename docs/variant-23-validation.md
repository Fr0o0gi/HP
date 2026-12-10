# Матрица проверки варианта №23

| Конструкция | Проверка |
|---|---|
| `!` комментарий строки | `test_line_comment_is_ignored` |
| `<!-- ... -->` комментарий блока | `test_block_comment_is_ignored` |
| Десятичные числа и знак | `test_decimal_number_is_parsed` и signed-number test |
| Строки в одинарных кавычках | `test_string_is_parsed` |
| Пустые и непустые массивы | empty-array и array tests |
| Пустые и непустые словари | empty-dictionary и dictionary tests |
| Вложенные структуры | `test_nested_values_are_parsed` |
| Константы | declaration, reference, duplicate and unknown-name tests |
| Инфиксные выражения | precedence, parentheses and arithmetic tests |
| `sort()` | literal-array and constant-array tests |
| Ошибочный синтаксис | integer, identifier, separator, value and comment tests |
| XML | scalar, array, dictionary, nested and empty-document tests |
| CLI | stdin, output file, missing argument and filesystem error tests |
| Примеры | `test_all_domain_examples_are_valid` validates all three files |

Тесты запускаются одной командой: `make check`.
