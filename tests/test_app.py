import unittest

from app import CATEGORIES, PRODUCTS, app


class FurnitureStoreTestCase(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_catalog_shows_all_products_and_assets(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)

        for product in PRODUCTS:
            self.assertIn(product["name"], html)
            img_res = self.client.get(f"/static/{product['image']}")
            self.assertEqual(img_res.status_code, 200)
            img_res.close()

        css_res = self.client.get("/static/css/style.css")
        self.assertEqual(css_res.status_code, 200)
        css_res.close()

    def test_category_filters(self):
        for category in CATEGORIES:
            response = self.client.get(f"/?category={category}")
            self.assertEqual(response.status_code, 200)
            html = response.get_data(as_text=True)

            for product in PRODUCTS:
                if product["category"] == category:
                    self.assertIn(product["name"], html)
                else:
                    self.assertNotIn(product["name"], html)

    def test_search_filter(self):
        response = self.client.get("/?q=walnut")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn("Solid Walnut Dining Table", html)
        self.assertNotIn("Nordic Linen 3-Seater Sofa", html)

    def test_product_detail_and_404(self):
        for product in PRODUCTS:
            response = self.client.get(f"/product/{product['id']}")
            self.assertEqual(response.status_code, 200)
            self.assertIn(product["name"], response.get_data(as_text=True))

        missing = self.client.get("/product/999")
        self.assertEqual(missing.status_code, 404)

    def test_cart_flow(self):
        add_res = self.client.post("/cart/add/1", follow_redirects=True)
        self.assertEqual(add_res.status_code, 200)
        self.assertIn("Nordic Linen 3-Seater Sofa", add_res.get_data(as_text=True))

        upd_res = self.client.post(
            "/cart/update/1", data={"quantity": "2"}, follow_redirects=True
        )
        self.assertEqual(upd_res.status_code, 200)
        self.assertIn("$1,798", upd_res.get_data(as_text=True))

        rem_res = self.client.post("/cart/remove/1", follow_redirects=True)
        self.assertEqual(rem_res.status_code, 200)
        self.assertIn("Your cart is currently empty", rem_res.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
