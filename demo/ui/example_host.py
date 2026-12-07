"""Поиск примеров, дерево коллекции и запуск запроса."""

from __future__ import annotations

import ast
import importlib
import inspect
import pkgutil
import textwrap
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Callable, Optional

import demo.examples as examples_package
from demo.connector import DemoConnector
from demo.examples.sample import Sample
from rbsoftskkm import KmConfirmationType, MarkingPlannedStatus, MeasureOfQuantity, SkkmConnector

if TYPE_CHECKING:
    from demo.connection_settings import ConnectionSettings

ROOT_ORDER = [
    "Авторизация",
    "Служебные",
    "Администрирование",
    "Работа с ККМ",
    "Другие примеры Python",
]

KNOWN_ORDER = {
    "ККТ": 0,
    "Служба": 1,
    "Кассовые смены": 0,
    "Отчеты": 1,
    "Печать чеков": 2,
    "Примеры чеков": 0,
    "Корректировочные чеки": 3,
    "Корректировки ФФД 1.0.5": 0,
    "Корректировки ФФД 1.2": 1,
    "Денежный ящик": 4,
    "Нефискальные чеки": 5,
    "Рекламные чеки": 0,
    "Работа с картинками": 1,
    "Очередь": 6,
    "Работа с маркировкой": 7,
    "Фискализация": 8,
    "Шаблоны чека": 9,
    "Операции": 10,
}

OTHER_GROUP = "Прочее"
LAST = 1_000_000

PANEL_FIELDS = {
    "cashierName",
    "cashierVatin",
    "documentId",
    "fromDate",
    "toDate",
    "filePath",
    "pool",
    "checkNumber",
    "cashAmount",
    "guid",
    "confirmationType",
    "codes",
    "shiftNumber",
    "isProcessed",
    "markingCode",
    "markingQuantity",
    "measureOfQuantity",
    "fractionalQuantityNumerator",
    "fractionalQuantityDenominator",
    "plannedStatus",
    "notSendToServer",
    "waitForResult",
}


@dataclass(eq=False)
class ExampleItem:
    """Один запрос коллекции: где показать, что вызвать."""

    GroupPath: list[str]
    Title: str
    NeedDocumentId: bool
    SortOrder: int
    Instance: Sample
    MethodName: str
    Fields: set[str]

    @property
    def DisplayName(self) -> str:
        return self.Instance.ConnectorMethod or self.MethodName

    @property
    def Method(self) -> Callable[[], SkkmConnector]:
        method: Callable[[], SkkmConnector] = getattr(self.Instance, self.MethodName)
        return method


@dataclass
class ExampleTreeNode:
    Title: str = ""
    Item: Optional[ExampleItem] = None
    Children: list["ExampleTreeNode"] = field(default_factory=list)


def discover() -> list[ExampleItem]:
    """Примеры находятся сканированием пакета: регистрировать вручную не нужно."""
    items: list[ExampleItem] = []
    for module_info in pkgutil.walk_packages(examples_package.__path__, examples_package.__name__ + "."):
        module = importlib.import_module(module_info.name)
        for _, member in inspect.getmembers(module, inspect.isclass):
            if not issubclass(member, Sample) or member is Sample or member.__module__ != module.__name__:
                continue
            items.append(from_class(member))
    items.sort(key=lambda item: ("/".join(item.GroupPath), item.Title))
    return items


def from_class(target: type[Sample]) -> ExampleItem:
    method_name = next(name for name, value in vars(target).items() if callable(value) and not name.startswith("_"))
    group_path = [part.strip() for part in str(target.GroupPath).split("|") if part.strip()]
    method = getattr(target, method_name)
    try:
        tree = ast.parse(textwrap.dedent(inspect.getsource(method)))
        fields = {
            node.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Attribute)
            and isinstance(node.value, ast.Name)
            and node.value.id == "self"
            and node.attr in PANEL_FIELDS
        }
    except (OSError, TypeError, SyntaxError):
        fields = set()
    if target.NeedGuid:
        fields.add("guid")
    if target.NeedDocumentId:
        fields.add("documentId")
    return ExampleItem(
        GroupPath=group_path or [OTHER_GROUP],
        Title=target.Title or target.__name__,
        NeedDocumentId="documentId" in fields
        and not target.DocumentIdOptional
        and (bool(target.ConnectorMethod) or target.NeedDocumentId),
        SortOrder=int(target.SortOrder),
        Instance=target(),
        MethodName=method_name,
        Fields=fields,
    )


def build_tree() -> list[ExampleTreeNode]:
    roots: dict[str, ExampleTreeNode] = {}
    for item in discover():
        path = item.GroupPath
        if not item.Instance.ConnectorMethod:
            path = ["Другие примеры Python", *path]
        node = get_or_create_root(roots, path[0])
        for title in path[1:]:
            node = get_or_create_child(node, title)
        node.Children.append(ExampleTreeNode(Title=item.Title, Item=item))

    ordered = sorted(roots.values(), key=lambda node: root_index(node.Title))
    return [sort_node(node) for node in ordered]


def get_or_create_root(roots: dict[str, ExampleTreeNode], title: str) -> ExampleTreeNode:
    node = roots.get(title)
    if node is None:
        node = ExampleTreeNode(Title=title)
        roots[title] = node
    return node


def get_or_create_child(parent: ExampleTreeNode, title: str) -> ExampleTreeNode:
    for child in parent.Children:
        if child.Item is None and child.Title == title:
            return child
    node = ExampleTreeNode(Title=title)
    parent.Children.append(node)
    return node


def sort_node(node: ExampleTreeNode) -> ExampleTreeNode:
    node.Children.sort(key=child_key)
    for child in node.Children:
        if child.Item is None:
            sort_node(child)
    return node


def child_key(node: ExampleTreeNode) -> tuple[int, int, str]:
    if node.Item is None:
        return (0, KNOWN_ORDER.get(node.Title, LAST), node.Title)
    return (1, node.Item.SortOrder, node.Title)


def root_index(title: str) -> int:
    return ROOT_ORDER.index(title) if title in ROOT_ORDER else LAST


class ExampleRunner:
    """Подставляет значения формы перед выполнением примера."""

    @staticmethod
    def apply_connection(sample: Sample, connection: "ConnectionSettings", session: DemoConnector) -> None:
        session.Host, session.Port, session.UseHttps = connection.server_address()
        session.Token = connection.Token.strip()
        session.ProcessedFilter = connection.IsProcessed
        sample.kkm = session
        sample.output.clear()
        sample.deviceName = connection.Device.strip()
        sample.cashierName = connection.Cashier.strip()
        sample.cashierVatin = connection.CashierVatin.strip()
        sample.documentId = connection.DocumentId.strip()
        sample.fromDate = connection.From
        sample.toDate = connection.To
        sample.filePath = connection.FilePath
        sample.pool = connection.Pool.strip()
        sample.checkNumber = connection.CheckNumber
        sample.cashAmount = connection.CashAmount
        sample.guid = connection.Guid.strip()
        sample.confirmationType = KmConfirmationType(connection.ConfirmationType)
        sample.codes = connection.Codes
        sample.shiftNumber = connection.ShiftNumber
        sample.isProcessed = connection.IsProcessed
        sample.markingCode = connection.MarkingCode.strip()
        sample.markingQuantity = connection.MarkingQuantity
        sample.measureOfQuantity = MeasureOfQuantity(connection.MeasureOfQuantity)
        sample.fractionalQuantityNumerator = connection.FractionalQuantityNumerator
        sample.fractionalQuantityDenominator = connection.FractionalQuantityDenominator
        sample.plannedStatus = MarkingPlannedStatus(connection.PlannedStatus)
        sample.notSendToServer = connection.NotSendToServer
        sample.waitForResult = connection.WaitForResult
        session.ReportFrom = connection.From
        session.ReportTo = connection.To

    @staticmethod
    def invoke(example: ExampleItem) -> SkkmConnector:
        return example.Method()
