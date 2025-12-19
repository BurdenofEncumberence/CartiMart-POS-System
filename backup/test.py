import sys
from PyQt6.QtWidgets import QApplication

print("=" * 60)
print("TESTING INDIVIDUAL PAGES")
print("=" * 60)

app = QApplication(sys.argv)

try:
    print("\n[TEST 1/5] Testing DashboardPage...")
    from view_system import DashboardPage

    dash = DashboardPage()
    print("✓ DashboardPage OK")

except Exception as e:
    print(f"✗ DashboardPage CRASHED: {e}")
    import traceback

    traceback.print_exc()
    sys.exit(1)

try:
    print("\n[TEST 2/5] Testing PosPage...")
    from view_system import PosPage

    pos = PosPage()
    print("✓ PosPage OK")

except Exception as e:
    print(f"✗ PosPage CRASHED: {e}")
    import traceback

    traceback.print_exc()
    sys.exit(1)

try:
    print("\n[TEST 3/5] Testing InventoryPage...")
    from view_system import InventoryPage

    inv = InventoryPage()
    print("✓ InventoryPage OK")

except Exception as e:
    print(f"✗ InventoryPage CRASHED: {e}")
    import traceback

    traceback.print_exc()
    sys.exit(1)

try:
    print("\n[TEST 4/5] Testing ReportsPage...")
    from view_system import ReportsPage

    rep = ReportsPage()
    print("✓ ReportsPage OK")

except Exception as e:
    print(f"✗ ReportsPage CRASHED: {e}")
    import traceback

    traceback.print_exc()
    sys.exit(1)

try:
    print("\n[TEST 5/5] Testing MainSystemView (full system)...")
    from view_system import MainSystemView

    main = MainSystemView()
    print("✓ MainSystemView OK")
    main.show()

    print("\n" + "=" * 60)
    print("ALL PAGES CREATED SUCCESSFULLY!")
    print("Close the window to exit.")
    print("=" * 60)

    sys.exit(app.exec())

except Exception as e:
    print(f"✗ MainSystemView CRASHED: {e}")
    import traceback

    traceback.print_exc()
    sys.exit(1)