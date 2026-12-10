from collections.abc import Callable
from pathlib import Path

from exceptions import (
    CustomerNotFoundError,
    ECommerceError,
    InsufficientStockError,
    PaymentFailedError,
    ProductNotFoundError,
    StorageError,
    ValidationError,
)
from models.domain import CreditCardPayment, Customer, EWalletPayment, Order, Product
from models.services import StoreService
from storage.persistence import JsonStorage

BASE_DIR: Path = Path(__file__).resolve().parent
MINIMUM_STOCK: int = 20
REFILL_QUANTITY: int = 100


def seed_default_service() -> StoreService:
    service = StoreService()
    service.register_product(Product("P001", "Laptop Gaming 15 Inch", 12_500_000, 200))
    service.register_product(Product("P002", "Mouse Wireless", 150_000, 500))
    service.register_product(Product("P003", "Keyboard Mekanik", 450_000, 300))
    service.register_product(
        Product.create_discounted_product("P004", "Headset Bluetooth", 500_000, 150, 20)
    )
    service.register_customer(Customer("C001", "Budi Santoso", "budi.santoso@example.com"))
    service.register_customer(Customer("C002", "Siti Rahma", "siti.rahma@example.com"))
    return service


def load_service(storage: JsonStorage) -> StoreService:
    try:
        data = storage.load()
        service = StoreService.from_dict(data)
    except (StorageError, ValidationError, CustomerNotFoundError) as error:
        print(f"[PERINGATAN] Data awal gagal dimuat ({error}). Menggunakan data bawaan.")
        return seed_default_service()
    else:
        print(f"[INFO] Data dimuat dari {storage.file_path}")
        return service


def ensure_minimum_stock(service: StoreService) -> None:
    for product in service.list_products():
        if product.stock < MINIMUM_STOCK:
            product.restock(REFILL_QUANTITY)
            print(f"[INFO] Restock otomatis {product.sku}: stok kini {product.stock}")


def summarize_order(order: Order) -> str:
    return (
        f"{order.order_id} | {order.customer.name} | {order.payment_provider} | "
        f"total Rp{order.total:,.2f} | status {order.status}"
    )


def run_scenario(title: str, action: Callable[[], str]) -> None:
    print(f"\n=== {title} ===")
    try:
        result = action()
    except InsufficientStockError as error:
        print(f"[STOK] {error}")
    except ProductNotFoundError as error:
        print(f"[PRODUK] {error}")
    except PaymentFailedError as error:
        print(f"[PEMBAYARAN] {error}")
    except ValidationError as error:
        print(f"[VALIDASI] {error}")
    except ECommerceError as error:
        print(f"[SISTEM] {error}")
    else:
        print(f"[SUKSES] {result}")
    finally:
        print("-" * 60)


def set_product_price(product: Product, value: float) -> str:
    product.price = value
    return f"Harga {product.sku} menjadi Rp{product.price:,.2f}"


def set_product_stock(product: Product, value: int) -> str:
    product.stock = value
    return f"Stok {product.sku} menjadi {product.stock}"


def run_demo(service: StoreService) -> None:
    ensure_minimum_stock(service)
    print("\nInventaris awal:")
    for line in service.inventory_report():
        print(f"  {line}")

    ewallet = EWalletPayment("EW-0812", 5_000_000)
    card = CreditCardPayment("4111 1111 1111 1111", 20_000_000)
    poor_wallet = EWalletPayment("EW-0999", 100_000)

    run_scenario(
        "Skenario 1: Pesanan sukses via E-Wallet",
        lambda: summarize_order(
            service.place_order("C001", [("P002", 2), ("P003", 1)], ewallet)
        ),
    )
    run_scenario(
        "Skenario 2: Pesanan sukses via Credit Card",
        lambda: summarize_order(service.place_order("C002", [("P001", 1)], card)),
    )
    run_scenario(
        "Skenario 3: Stok tidak mencukupi",
        lambda: summarize_order(service.place_order("C001", [("P002", 99_999)], ewallet)),
    )
    run_scenario(
        "Skenario 4: Produk tidak ditemukan",
        lambda: summarize_order(service.place_order("C001", [("P999", 1)], ewallet)),
    )
    run_scenario(
        "Skenario 5: Pelanggan tidak ditemukan",
        lambda: summarize_order(service.place_order("C999", [("P002", 1)], ewallet)),
    )
    run_scenario(
        "Skenario 6: Pembayaran gagal (saldo kurang)",
        lambda: summarize_order(service.place_order("C002", [("P003", 1)], poor_wallet)),
    )
    run_scenario(
        "Skenario 7: Jumlah item tidak valid",
        lambda: summarize_order(service.place_order("C001", [("P002", 0)], ewallet)),
    )
    run_scenario(
        "Skenario 8: Setter harga menolak nilai negatif",
        lambda: set_product_price(service.get_product("P002"), -500),
    )
    run_scenario(
        "Skenario 9: Setter stok menolak nilai negatif",
        lambda: set_product_stock(service.get_product("P002"), -1),
    )
    run_scenario(
        "Skenario 10: Produk diskon dan pajak statis",
        lambda: (
            f"{Product.create_discounted_product('P900', 'Monitor', 2_000_000, 10, 15).name} "
            f"| pajak atas Rp1.000.000 = Rp{Product.calculate_tax(1_000_000):,.2f}"
        ),
    )

    print("\nInventaris akhir:")
    for line in service.inventory_report():
        print(f"  {line}")


def persist_and_verify(service: StoreService, storage: JsonStorage) -> None:
    try:
        storage.save(service.to_dict())
        reloaded = StoreService.from_dict(storage.load())
    except ECommerceError as error:
        print(f"[GAGAL] Persistensi data bermasalah: {error}")
    else:
        print(f"\n[INFO] Data tersimpan ke {storage.file_path}")
        print(f"[INFO] Verifikasi muat ulang: {len(reloaded.orders)} pesanan tercatat")
    finally:
        print("[INFO] Proses persistensi selesai")


def main() -> None:
    storage = JsonStorage.from_base_dir(BASE_DIR)
    service = load_service(storage)
    run_demo(service)
    persist_and_verify(service, storage)


if __name__ == "__main__":
    main()
