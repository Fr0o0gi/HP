"""Синтаксический разбор и вычисление констант учебного языка."""

import ast
from copy import deepcopy
from decimal import Decimal, InvalidOperation
from operator import add, mul, sub
from pathlib import Path

from lark import Lark, Transformer, UnexpectedInput
from lark.exceptions import VisitError


class ConfigSyntaxError(ValueError):
    """Ошибка синтаксиса с координатами исходного текста."""


class ConfigEvaluationError(ValueError):
    """Ошибка вычисления константного выражения."""


class _Evaluator(Transformer):
    """Преобразует дерево Lark в значения Python слева направо."""

    def __init__(self):
        """Создаёт контекст вычисления с пустым набором констант."""
        super().__init__()
        self.constants = {}

    def start(self, children):
        """Возвращает значения документа без объявлений констант."""
        return [value for value in children if value is not None]

    def number(self, children):
        """Преобразует десятичный токен в Decimal."""
        try:
            return Decimal(str(children[0]))
        except InvalidOperation as error:
            raise ConfigEvaluationError("Некорректное число") from error

    def integer(self, children):
        """Преобразует целый литерал внутри выражения в Decimal."""
        return Decimal(str(children[0]))

    def string(self, children):
        """Безопасно декодирует строковый литерал."""
        return ast.literal_eval(str(children[0]))

    def array(self, children):
        """Создаёт список из элементов массива."""
        return [item for item in children if item is not None]

    def pair(self, children):
        """Возвращает пару ключ-значение словаря."""
        return str(children[0]), children[1]

    def object(self, children):
        """Создаёт словарь и запрещает повторяющиеся ключи."""
        result = {}
        for key, value in children:
            if key in result:
                raise ConfigEvaluationError(
                    f"Повторяющийся ключ: {key}"
                )
            result[key] = value
        return result

    def const_decl(self, children):
        """Сохраняет значение новой константы в текущем контексте."""
        name, value = str(children[0]), children[1]
        if name in self.constants:
            raise ConfigEvaluationError(
                f"Константа уже объявлена: {name}"
            )
        self.constants[name] = deepcopy(value)
        return None

    def const_ref(self, children):
        """Возвращает копию ранее объявленной константы."""
        name = str(children[0])
        if name not in self.constants:
            raise ConfigEvaluationError(f"Неизвестная константа: {name}")
        return deepcopy(self.constants[name])

    def sort_arg(self, children):
        """Возвращает аргумент функции сортировки."""
        return children[0]

    def sort_call(self, children):
        """Сортирует числовой массив или массив из константы."""
        argument = children[0]
        if not isinstance(argument, list):
            name = str(argument)
            if name not in self.constants:
                raise ConfigEvaluationError(
                    f"Неизвестная константа: {name}"
                )
            argument = deepcopy(self.constants[name])
        if not isinstance(argument, list):
            raise ConfigEvaluationError(
                "sort() ожидает массив чисел"
            )
        if not all(isinstance(item, Decimal) for item in argument):
            raise ConfigEvaluationError(
                "sort() поддерживает только массивы чисел"
            )
        return sorted(argument)

    def expression(self, children):
        """Возвращает вычисленное значение выражения."""
        return children[0]

    def expr(self, children):
        """Вычисляет операции сложения и вычитания слева направо."""
        return self._fold(children, {"+": add, "-": sub})

    def term(self, children):
        """Вычисляет умножение с приоритетом выше сложения."""
        return self._fold(children, {"*": mul})

    @staticmethod
    def _fold(children, operations):
        """Сворачивает последовательность операндов и операторов."""
        result = children[0]
        for index in range(1, len(children), 2):
            symbol = str(children[index])
            right = children[index + 1]
            if not isinstance(result, Decimal):
                raise ConfigEvaluationError(
                    "Арифметика определена только для чисел"
                )
            if not isinstance(right, Decimal):
                raise ConfigEvaluationError(
                    "Арифметика определена только для чисел"
                )
            result = operations[symbol](result, right)
        return result


_GRAMMAR_PATH = Path(__file__).with_name("grammar.lark")
_PARSER = Lark.open(
    str(_GRAMMAR_PATH),
    parser="lalr",
    start="start",
)


def parse_config(source):
    """Разбирает исходный текст и вычисляет объявления констант.

    Args:
        source: Текст на учебном конфигурационном языке.

    Returns:
        Список верхнеуровневых значений без объявлений констант.

    Raises:
        ConfigSyntaxError: При синтаксической ошибке.
        ConfigEvaluationError: При ошибке вычисления констант.
    """
    try:
        tree = _PARSER.parse(source)
    except UnexpectedInput as error:
        context = error.get_context(source, span=40).strip()
        message = (
            f"Синтаксическая ошибка: строка {error.line}, "
            f"столбец {error.column}"
        )
        if context:
            message = f"{message}\n{context}"
        raise ConfigSyntaxError(message) from error
    try:
        return _Evaluator().transform(tree)
    except VisitError as error:
        if isinstance(error.orig_exc, ConfigEvaluationError):
            raise error.orig_exc from error
        raise ConfigEvaluationError(str(error.orig_exc)) from error
