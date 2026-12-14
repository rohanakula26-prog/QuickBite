QUICKBITE - FOOD DELIVERY WEB APP (ACADEMIC DEMO)

TECHNOLOGY
- Python + Flask (backend)
- HTML, CSS, JavaScript (website)
- SQLite (database; created automatically)

FEATURES INCLUDED
- Customer registration and login
- Restaurant search by restaurant name, cuisine or dish
- Menu and add/remove cart items
- Cart subtotal and one-restaurant-per-order rule
- Coupon codes: WELCOME10 (10%) and QUICK20 (20%)
- Simulated UPI payment success/failure
- Order confirmation, order ID and estimated delivery
- Restaurant accept/reject dashboard
- Simulated delivery tracking status
- Customer feedback and star ratings

IMPORTANT DEMO LIMITATIONS
- UPI is simulated. No bank or payment gateway is connected.
- Delivery tracking is simulated. No real GPS or map provider is connected.
- Sample restaurants and menu items are demo data.
- Use HTTPS and production security practices before any real deployment.

WINDOWS SETUP
1. Install Python if it is not installed.
2. Extract the QuickBite folder.
3. Open the QuickBite folder in VS Code.
4. Open Terminal > New Terminal.
5. Run:
   py -m venv .venv
   .venv\Scripts\activate
   py -m pip install -r requirements.txt
   py app.py
6. Open this address in your browser:
   http://127.0.0.1:5000

DEMO RESTAURANT LOGIN
Email: restaurant@quickbite.test
Password: restaurant123

CUSTOMER FLOW
1. Register a customer account.
2. Login.
3. Add menu items from one restaurant to cart.
4. Open Cart > Proceed to checkout.
5. Enter delivery address.
6. Use WELCOME10 or QUICK20 if desired.
7. Choose successful demo payment and place order.
8. Open Track delivery and submit feedback.

PAYMENT FAILURE TEST
At checkout choose "Payment failed (test error handling)".
No order is created and cart items remain in the cart.

DATABASE
The file quickbite.db is created automatically in the project folder when the app starts.
To reset demo data, stop the server and delete quickbite.db. It will be recreated on next run.
SCRUM-5: Implemented restaurant search by restaurant name, cuisine, and dish.
SCRUM-6: Implemented cart items, quantity updates, item removal, and subtotal calculation.
SCRUM-7: Implemented simulated UPI payment with success and failure handling.
SCRUM-8: Implemented simulated live delivery tracking with status updates and progress bar.
SCRUM-9: Implemented restaurant dashboard to accept or reject customer orders.
SCRUM-10: Implemented order confirmation with order ID, payment details, delivery address, and estimated delivery time.
SCRUM-11: Implemented customer feedback and ratings with a rating selection and comment form.
SCRUM-14: Implemented coupon codes WELCOME10 and QUICK20 for 10% and 20% discounts.