class ECommerceError(Exception):
    category: str = "general"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class ValidationError(ECommerceError):
    def __init__(self, field: str, message: str) -> None:
        super().__init__(f"Validasi gagal pada '{field}': {message}")
        self.field = field


class InvalidPriceError(ValidationError):
    def __init__(self, value: object) -> None:
        super().__init__("price", f"harga harus berupa angka non-negatif, diterima {value!r}")
        self.value = value


class InvalidStockError(ValidationError):
    def __init__(self, value: object) -> None:
        super().__init__("stock", f"stok harus berupa bilangan bulat non-negatif, diterima {value!r}")
        self.value = value


class InvalidQuantityError(ValidationError):
    def __init__(self, value: object) -> None:
        super().__init__("quantity", f"jumlah harus berupa bilangan bulat positif, diterima {value!r}")
        self.value = value


class InventoryError(ECommerceError):
    category: str = "inventory"


class ProductNotFoundError(InventoryError):
    def __init__(self, sku: str) -> None:
        super().__init__(f"Produk dengan SKU '{sku}' tidak ditemukan")
        self.sku = sku


class InsufficientStockError(InventoryError):
    def __init__(self, sku: str, requested: int, available: int) -> None:
        super().__init__(
            f"Stok produk '{sku}' tidak mencukupi: diminta {requested}, tersedia {available}"
        )
        self.sku = sku
        self.requested = requested
        self.available = available


class OrderError(ECommerceError):
    category: str = "order"


class CustomerNotFoundError(OrderError):
    def __init__(self, customer_id: str) -> None:
        super().__init__(f"Pelanggan dengan ID '{customer_id}' tidak ditemukan")
        self.customer_id = customer_id


class EmptyOrderError(OrderError):
    def __init__(self, order_id: str) -> None:
        super().__init__(f"Pesanan '{order_id}' tidak memiliki item")
        self.order_id = order_id


class PaymentError(ECommerceError):
    category: str = "payment"


class PaymentFailedError(PaymentError):
    def __init__(self, provider: str, amount: float, reason: str) -> None:
        super().__init__(
            f"Pembayaran via {provider} sebesar Rp{amount:,.2f} gagal: {reason}"
        )
        self.provider = provider
        self.amount = amount
        self.reason = reason


class StorageError(ECommerceError):
    category: str = "storage"
