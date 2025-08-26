import unittest

import requests

Base_URL= "https://restful-booker.herokuapp.com"
USERNAME = "admin"
PASSWORD = "password123"

class BookingTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.token = None
        cls.booking_id = None
        cls.booking_data = {
            "firstname": "John",
            "lastname": "Doe",
            "totalprice": 150,
            "depositpaid": True,
            "bookingdates": {
                "checkin": "2023-10-01",
                "checkout": "2023-10-10"
            },
            "additionalneeds": "Breakfast"
        }

    def test_00_verify_api_health(self):
        print("Verifying API health...")
        try:
            response = requests.get(Base_URL,timeout=5)
            print("Status Code",response.status_code)
        except Exception as e:
            print(f"API is not reachable:, {str(e)}")

    def test_01_create_booking(self):
        booking_url = f"{Base_URL}/booking"
        print(f"Creating a new booking at {booking_url}...")

        try:
            response = requests.post(booking_url, json=self.booking_data,timeout=5)
            print(f"Response Status Code: {response.status_code}")
            print(f"Response Body: {response.text}")

            response_data = response.json()
            booking_id = response_data["bookingid"]
            print(f"Booking ID: {booking_id}")
            #checkin= response_data["booking"]["bookingdates"]["checkin"]
            #print(f"Checkin: {checkin}")
            self.__class__.booking_id = booking_id

        except Exception as e:
            self.fail(f"Booking creation failed: {str(e)}")

    def test_02_get_booking(self):
        print("Getting created booking...")

        # Create booking if not available (instead of skipping)
        if not self.__class__.booking_id:
            print("No booking ID found, creating booking first...")
            self._create_booking_helper()

        booking_url = f"{Base_URL}/booking/{self.__class__.booking_id}"
        print(f"Getting booking details from {booking_url}...")

        try:
            response = requests.get(booking_url, timeout=10)
            print(f"Response Status Code: {response.status_code}")
            print(f"Response Body: {response.text}")
            self.assertEqual(response.status_code, 200)
        except Exception as e:
            self.fail(f"Failed to get booking: {str(e)}")

    # Add this helper method to your class
    def _create_booking_helper(self):
        """Helper method to create a booking"""
        booking_url = f"{Base_URL}/booking"
        print(f"Helper: Creating booking at {booking_url}...")

        try:
            response = requests.post(booking_url, json=self.booking_data, timeout=10)
            print(f"Helper: Response Status Code: {response.status_code}")

            self.assertEqual(response.status_code, 200)

            response_data = response.json()
            booking_id = response_data["bookingid"]
            print(f"Helper: Created Booking ID: {booking_id}")

            self.__class__.booking_id = booking_id
            return booking_id

        except Exception as e:
            self.fail(f"Helper booking creation failed: {str(e)}")

    def test_03_Authentication(self):
        print("Authenticating...")
        auth_url = f"{Base_URL}/auth"
        auth_data = {
            "username": USERNAME,
            "password": PASSWORD
        }
        print(f"Authenticating at {auth_url}...")

        try:
            response = requests.post(auth_url, json=auth_data, timeout=5)
            print(f"Response Status Code: {response.status_code}")
            print(f"Response Body: {response.text}")

            response_data = response.json()
            token = response_data.get("token")
            if token:
                print(f"Authentication Token: {token}")
                self.__class__.token = token
            else:
                self.fail("Authentication failed: No token received.")
        except Exception as e:
            self.fail(f"Authentication failed: {str(e)}")

    def test_04_update_booking(self):
        print("updating booking...")

        # ✅ Create booking if not available (instead of skipping)
        if not self.__class__.booking_id:
            print("No booking ID found, creating booking first...")
            self._create_booking_helper()

        # ✅ Authenticate if token not available (instead of skipping)
        if not self.__class__.token:
            print("No token found, authenticating first...")
            self._authenticate_helper()

        # ✅ Fixed URL reference (removed extra .booking_id)
        update_url = f"{Base_URL}/booking/{self.__class__.booking_id}"
        print(f"Updating booking at {update_url}...")

        updated_data = self.booking_data.copy()
        updated_data.update({
            "firstname": "Jane",
            "lastname": "Rabbi",
        })

        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Cookie": f"token={self.__class__.token}"
        }

        try:
            response = requests.put(update_url, json=updated_data, headers=headers, timeout=10)
            print(f"Response Status Code: {response.status_code}")
            print(f"Response Body: {response.text}")

            # ✅ Added assertion to verify success
            self.assertEqual(response.status_code, 200)

        except Exception as e:
            self.fail(f"Failed to update booking: {str(e)}")

    def _update_booking_helper(self):
        """Helper method to create a booking"""
        booking_url = f"{Base_URL}/booking"
        print(f"Helper: Creating booking at {booking_url}...")

        try:
            response = requests.post(booking_url, json=self.booking_data, timeout=10)
            print(f"Helper: Response Status Code: {response.status_code}")
            print(f"Helper: Response Body: {response.text}")

            self.assertEqual(response.status_code, 200)

            response_data = response.json()
            booking_id = response_data["bookingid"]
            print(f"Helper: Created Booking ID: {booking_id}")

            # Set the class variable
            self.__class__.booking_id = booking_id
            return booking_id

        except Exception as e:
            self.fail(f"Helper booking creation failed: {str(e)}")

    def _authenticate_helper(self):
        """Helper method to get authentication token"""
        auth_url = f"{Base_URL}/auth"
        auth_data = {
            "username": USERNAME,
            "password": PASSWORD
        }
        print(f"Helper: Authenticating at {auth_url}...")

        try:
            response = requests.post(auth_url, json=auth_data, timeout=10)
            print(f"Helper: Response Status Code: {response.status_code}")
            print(f"Helper: Response Body: {response.text}")

            self.assertEqual(response.status_code, 200)

            response_data = response.json()
            token = response_data.get("token")

            if token:
                print(f"Helper: Authentication Token: {token}")
                self.__class__.token = token
                return token
            else:
                self.fail("Helper authentication failed: No token received.")

        except Exception as e:
            self.fail(f"Helper authentication failed: {str(e)}")

    def test_05_delete_booking(self):
        print("Deleting booking...")
        if not self.__class__.booking_id or not self.__class__.token:
            self.skipTest("Booking ID or token not available.")
        delete_url = f"{Base_URL}/booking/{self.__class__.booking_id}"
        print(f"Deleting booking at {delete_url}...")
        headers = {
            "Cookie": f"token={self.__class__.token}"
        }
        try:
            response = requests.delete(delete_url, headers=headers, timeout=5)
            print(f"Response Status Code: {response.status_code}")
            print(f"Response Body: {response.text}")
        except Exception as e:
            self.fail(f"Failed to delete booking: {str(e)}")