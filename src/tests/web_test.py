import unittest

from app import create_app


class TestWarehouseWebApp(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_create_and_list_multiple_warehouses(self):
        self.client.post("/warehouses", data={"name": "Food", "capacity": "20"})
        response = self.client.post(
            "/warehouses", data={"name": "Tools", "capacity": "12"}
        )

        self.assertEqual(response.status_code, 302)
        page = self.client.get("/")
        self.assertIn(b"Food", page.data)
        self.assertIn(b"Tools", page.data)
        self.assertIn(b"20.0", page.data)
        self.assertIn(b"12.0", page.data)

    def test_add_and_remove_stock_with_capacity_limits(self):
        self.client.post("/warehouses", data={"name": "Food", "capacity": "10"})

        self.client.post("/warehouses/1/add", data={"amount": "7"})
        page = self.client.post("/warehouses/1/add", data={"amount": "8"})
        self.assertEqual(page.status_code, 302)
        self.assertIn(b"Added 3 to Food", self.client.get("/").data)

        self.client.post("/warehouses/1/remove", data={"amount": "12"})
        self.assertIn(b"Balance: 0.0 / 10.0", self.client.get("/").data)

    def test_reject_invalid_warehouse_and_stock_input(self):
        self.client.post("/warehouses", data={"name": " ", "capacity": "10"})
        self.client.post("/warehouses", data={"name": "Food", "capacity": "nan"})
        self.assertIn(b"No warehouses yet.", self.client.get("/").data)

        self.client.post("/warehouses", data={"name": "Food", "capacity": "10"})
        self.client.post("/warehouses/1/add", data={"amount": "-2"})
        self.client.post("/warehouses/1/add", data={"amount": "inf"})
        self.assertIn(b"Balance: 0 / 10.0", self.client.get("/").data)

    def test_unknown_warehouse_returns_not_found(self):
        response = self.client.post("/warehouses/42/add", data={"amount": "1"})

        self.assertEqual(response.status_code, 404)

    def test_delete_warehouse(self):
        self.client.post("/warehouses", data={"name": "Food", "capacity": "10"})
        self.assertIn(b"Delete warehouse", self.client.get("/").data)

        response = self.client.post("/warehouses/1/delete")

        self.assertEqual(response.status_code, 302)
        self.assertIn(b"Deleted warehouse: Food.", self.client.get("/").data)
        self.assertEqual(
            self.client.post("/warehouses/1/delete").status_code, 404
        )
