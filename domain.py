import re
from typing import Any, Self

from exceptions import (
    InsufficientStockError,
    InvalidPriceError,
    InvalidQuantityError,
    InvalidStockError,
    PaymentFailedError,
    ValidationError,
)
from models.base import PaymentGateway

DEFAULT_TAX_RATE: float = 0.11
EMAIL_PATTERN: re.Pattern[str] = re.compile(r"^[\w.+-]+@[\w-]+\.[\w.-]+$")


def _read_field(data: dict[str, Any], key: str) -> Any:
    try:
        return data[key]
    except KeyError as error:
        raise ValidationError(key, "kunci data tidak ditemukan") from error


class Product:
    def __init__(self, sku: str, name: str, price: float, stock: int) -> None:
        if not isinstance(sku, str) or not sku.strip():
            raise ValidationError("sku", "SKU tidak boleh kosong")
        if not isinstance(name, str) or not name.strip():
            raise ValidationError("name", "nama produk tidak boleh kosong")
        self.__sku = sku.strip()
        self.name = name.strip()
        self.price = price
        self.stock = stock

    @property
    def sku(self) -> str:
        return self.__sku

    @property
    def price(self) -> float:
        return self.__price

    @price.setter
    def price(self, value: float) -> None:
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
            raise InvalidPriceError(value)
        self.__price = float(value)

    @property
    def stock(self) -> int:
        return self.__stock

    @stock.setter
    def stock(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise InvalidStockError(value)
        self.__stock = value

    def is_available(self, quantity: int) -> bool:
        return self.__stock >= quantity

    def reduce_stock(self, quantity: int) -> None:
        self.ensure_valid_quantity(quantity)
        if not self.is_available(quantity):
            raise InsufficientStockError(self.__sku, quantity, self.__stock)
        self.stock = self.__stock - quantity

    def restock(self, quantity: int) -> None:
        self.ensure_valid_quantity(quantity)
        self.stock = self.__stock + quantity

    def to_dict(self) -> dict[str, Any]:
        return {
            "sku": self.__sku,
            "name": self.name,
            "price": self.__price,
            "stock": self.__stock,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Self:
        return cls(
            _read_field(data, "sku"),
            _read_field(data, "name"),
            _read_field(data, "price"),
            _read_field(data, "stock"),
        )

    @classmethod
    def create_discounted_product(
        cls,
        sku: str,
        name: str,
        base_price: float,
        stock: int,
        discount_percent: float,
    ) -> Self:
        if (
            isinstance(discount_percent, bool)
            or not isinstance(discount_percent, (int, float))
            or not 0 <= discount_percent <= 100
        ):
            raise ValidationError("discount_percent", "diskon harus berada pada rentang 0 hingga 100")
        discounted_price = round(base_price * (1 - discount_percent / 100), 2)
        return cls(sku, f"{name} (Diskon {discount_percent:g}%)", discounted_price, stock)

    @staticmethod
    def calculate_tax(amount: float, rate: float = DEFAULT_TAX_RATE) -> float:
        if amount < 0 or rate < 0:
            raise ValidationError("tax", "nominal dan tarif pajak tidak boleh negatif")
        return round(amount * rate, 2)

    @staticmethod
    def ensure_valid_quantity(quantity: int) -> int:
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise InvalidQuantityError(quantity)
        return quantity


class Customer:
    def __init__(self, customer_id: str, name: str, email: str) -> None:
        if not isinstance(customer_id, str) or not customer_id.strip():
            raise ValidationError("customer_id", "ID pelanggan tidak boleh kosong")
        if not isinstance(name, str) or not name.strip():
            raise ValidationError("name", "nama pelanggan tidak boleh kosong")
        self.__customer_id = customer_id.strip()
        self.name = name.strip()
        self.email = email

    @property
    def customer_id(self) -> str:
        return self.__customer_id

    @property
    def email(self) -> str:
        return self.__email

    @email.setter
    def email(self, value: str) -> None:
        if not isinstance(value, str) or not EMAIL_PATTERN.match(value):
            raise ValidationError("email", f"format email tidak valid: {value!r}")
        self.__email = value

    def to_dict(self) -> dict[str, Any]:
        return {
            "customer_id": self.__customer_id,
            "name": self.name,
            "email": self.__email,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Self:
        return cls(
            _read_field(data, "customer_id"),
            _read_field(data, "name"),
            _read_field(data, "email"),
        )


class CreditCardPayment(PaymentGateway):
    def __init__(self, card_number: str, credit_limit: float) -> None:
        super().__init__("Credit Card")
        digits = card_number.replace(" ", "") if isinstance(card_number, str) else ""
        if not digits.isdigit() or not 13 <= len(digits) <= 19:
            raise ValidationError("card_number", "nomor kartu harus 13 hingga 19 digit")
        if isinstance(credit_limit, bool) or not isinstance(credit_limit, (int, float)) or credit_limit < 0:
            raise ValidationError("credit_limit", "limit kredit harus berupa angka non-negatif")
        self.__card_number = digits
        self.__credit_limit = float(credit_limit)

    @property
    def masked_number(self) -> str:
        return f"**** **** **** {self.__card_number[-4:]}"

    @property
    def available_limit(self) -> float:
        return self.__credit_limit

    def process_payment(self, amount: float) -> bool:
        if amount <= 0:
            raise PaymentFailedError(self.provider_name, amount, "nominal pembayaran harus lebih dari nol")
        if amount > self.__credit_limit:
            return False
        self.__credit_limit = round(self.__credit_limit - amount, 2)
        return True

    def describe(self) -> str:
        return f"{self.provider_name} {self.masked_number}"


class EWalletPayment(PaymentGateway):
    def __init__(self, wallet_id: str, balance: float) -> None:
        super().__init__("E-Wallet")
        if not isinstance(wallet_id, str) or not wallet_id.strip():
            raise ValidationError("wallet_id", "ID dompet tidak boleh kosong")
        if isinstance(balance, bool) or not isinstance(balance, (int, float)) or balance < 0:
            raise ValidationError("balance", "saldo harus berupa angka non-negatif")
        self.__wallet_id = wallet_id.strip()
        self.__balance = float(balance)

    @property
    def balance(self) -> float:
        return self.__balance

    def top_up(self, amount: float) -> None:
        if amount <= 0:
            raise ValidationError("amount", "nominal top up harus lebih dari nol")
        self.__balance = round(self.__balance + amount, 2)

    def process_payment(self, amount: float) -> bool:
        if amount <= 0:
            raise PaymentFailedError(self.provider_name, amount, "nominal pembayaran harus lebih dari nol")
        if amount > self.__balance:
            return False
        self.__balance = round(self.__balance - amount, 2)
        return True

    def describe(self) -> str:
        return f"{self.provider_name} {self.__wallet_id}"


class OrderItem:
    def __init__(self, sku: str, name: str, unit_price: float, quantity: int) -> None:
        self.sku = sku
        self.name = name
        self.unit_price = unit_price
        self.quantity = Product.ensure_valid_quantity(quantity)

    @property
    def subtotal(self) -> float:
        return round(self.unit_price * self.quantity, 2)

    def to_dict(self) -> dict[str, Any]:
        return {
            "sku": self.sku,
            "name": self.name,
            "unit_price": self.unit_price,
            "quantity": self.quantity,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Self:
        return cls(
            _read_field(data, "sku"),
            _read_field(data, "name"),
            _read_field(data, "unit_price"),
            _read_field(data, "quantity"),
        )


class Order:
    STATUS_PENDING: str = "PENDING"
    STATUS_PAID: str = "PAID"
    STATUS_FAILED: str = "FAILED"

    def __init__(
        self,
        order_id: str,
        customer: Customer,
        initial_items: list[tuple[Product, int]] | None = None,
    ) -> None:
        if not isinstance(order_id, str) or not order_id.strip():
            raise ValidationError("order_id", "ID pesanan tidak boleh kosong")
        self.order_id = order_id
        self.customer = customer
        self.status = Order.STATUS_PENDING
        self.payment_provider = ""
        self.__items: list[OrderItem] = []
        for product, quantity in initial_items or []:
            self.add_item(product, quantity)

    @property
    def items(self) -> tuple[OrderItem, ...]:
        return tuple(self.__items)

    @property
    def subtotal(self) -> float:
        return round(sum(item.subtotal for item in self.__items), 2)

    @property
    def tax(self) -> float:
        return Product.calculate_tax(self.subtotal)

    @property
    def total(self) -> float:
        return round(self.subtotal + self.tax, 2)

    def quantity_of(self, sku: str) -> int:
        return sum(item.quantity for item in self.__items if item.sku == sku)

    def add_item(self, product: Product, quantity: int) -> None:
        Product.ensure_valid_quantity(quantity)
        requested = quantity + self.quantity_of(product.sku)
        if not product.is_available(requested):
            raise InsufficientStockError(product.sku, requested, product.stock)
        for item in self.__items:
            if item.sku == product.sku:
                item.quantity += quantity
                return
        self.__items.append(OrderItem(product.sku, product.name, product.price, quantity))

    def to_dict(self) -> dict[str, Any]:
        return {
            "order_id": self.order_id,
            "customer_id": self.customer.customer_id,
            "status": self.status,
            "payment_provider": self.payment_provider,
            "items": [item.to_dict() for item in self.__items],
            "subtotal": self.subtotal,
            "tax": self.tax,
            "total": self.total,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any], customer: Customer) -> Self:
        order = cls(_read_field(data, "order_id"), customer)
        order.status = _read_field(data, "status")
        order.payment_provider = _read_field(data, "payment_provider")
        order.__items = [OrderItem.from_dict(item) for item in _read_field(data, "items")]
        return order
