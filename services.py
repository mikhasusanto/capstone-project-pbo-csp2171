from typing import Any, Self

from exceptions import (
    CustomerNotFoundError,
    ECommerceError,
    EmptyOrderError,
    InsufficientStockError,
    PaymentFailedError,
    ProductNotFoundError,
)
from models.base import PaymentGateway
from models.domain import Customer, Order, Product


class StoreService:
    def __init__(
        self,
        products: dict[str, Product] | None = None,
        customers: dict[str, Customer] | None = None,
        orders: dict[str, Order] | None = None,
    ) -> None:
        self.__products: dict[str, Product] = dict(products or {})
        self.__customers: dict[str, Customer] = dict(customers or {})
        self.__orders: dict[str, Order] = dict(orders or {})

    @property
    def orders(self) -> tuple[Order, ...]:
        return tuple(self.__orders.values())

    def register_product(self, product: Product) -> None:
        self.__products[product.sku] = product

    def register_customer(self, customer: Customer) -> None:
        self.__customers[customer.customer_id] = customer

    def get_product(self, sku: str) -> Product:
        try:
            return self.__products[sku]
        except KeyError as error:
            raise ProductNotFoundError(sku) from error

    def get_customer(self, customer_id: str) -> Customer:
        try:
            return self.__customers[customer_id]
        except KeyError as error:
            raise CustomerNotFoundError(customer_id) from error

    def list_products(self) -> list[Product]:
        return list(self.__products.values())

    def inventory_report(self) -> list[str]:
        return [
            f"{product.sku} | {product.name} | Rp{product.price:,.2f} | stok {product.stock}"
            for product in self.__products.values()
        ]

    def create_order(self, customer_id: str, items: list[tuple[str, int]]) -> Order:
        if not items:
            raise EmptyOrderError("(baru)")
        customer = self.get_customer(customer_id)
        order = Order(self.__generate_order_id(), customer)
        for sku, quantity in items:
            order.add_item(self.get_product(sku), quantity)
        return order

    def checkout(self, order: Order, gateway: PaymentGateway) -> bool:
        order.payment_provider = gateway.provider_name
        try:
            self.__verify_order(order)
            if not gateway.process_payment(order.total):
                raise PaymentFailedError(
                    gateway.provider_name,
                    order.total,
                    "saldo atau limit tidak mencukupi",
                )
        except ECommerceError:
            order.status = Order.STATUS_FAILED
            raise
        else:
            for item in order.items:
                self.get_product(item.sku).reduce_stock(item.quantity)
            order.status = Order.STATUS_PAID
            return True
        finally:
            self.__orders[order.order_id] = order

    def place_order(
        self,
        customer_id: str,
        items: list[tuple[str, int]],
        gateway: PaymentGateway,
    ) -> Order:
        order = self.create_order(customer_id, items)
        self.checkout(order, gateway)
        return order

    def to_dict(self) -> dict[str, Any]:
        return {
            "products": [product.to_dict() for product in self.__products.values()],
            "customers": [customer.to_dict() for customer in self.__customers.values()],
            "orders": [order.to_dict() for order in self.__orders.values()],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Self:
        products = {
            product.sku: product
            for product in (Product.from_dict(item) for item in data.get("products", []))
        }
        customers = {
            customer.customer_id: customer
            for customer in (Customer.from_dict(item) for item in data.get("customers", []))
        }
        orders: dict[str, Order] = {}
        for order_data in data.get("orders", []):
            customer_id = str(order_data.get("customer_id", ""))
            customer = customers.get(customer_id)
            if customer is None:
                raise CustomerNotFoundError(customer_id)
            order = Order.from_dict(order_data, customer)
            orders[order.order_id] = order
        return cls(products, customers, orders)

    def __verify_order(self, order: Order) -> None:
        if not order.items:
            raise EmptyOrderError(order.order_id)
        for item in order.items:
            product = self.get_product(item.sku)
            if not product.is_available(item.quantity):
                raise InsufficientStockError(item.sku, item.quantity, product.stock)

    def __generate_order_id(self) -> str:
        numbers = [
            int(order_id.rsplit("-", 1)[-1])
            for order_id in self.__orders
            if order_id.rsplit("-", 1)[-1].isdigit()
        ]
        return f"ORD-{max(numbers, default=0) + 1:04d}"
