# Flamzys: a kebab takeaway ordering site in Django

A mini project based on the kind of site small takeaways use: customers browse a numbered menu,
pick collection or delivery, place an order without an account, and follow its progress.
Staff manage the menu and update order status from the Django admin.

The brand, address and phone number are made up.

## Features

- Home page with a "menu board" of featured items
- Menu grouped by category, with spicy and vegetarian tags
- Cart stored in the session (no login needed)
- Collection or delivery, with a delivery fee and a minimum order for delivery
- Checkout form with validation (address only asked for on delivery)
- Each order gets a random 6-character code; the order page shows its progress and refreshes every 30 seconds
- "Track order" page to look an order up by its code
- Admin: edit menu items and prices, change order status straight from the order list
- 12 automated tests

## Run it (Windows)

Double-click `run.bat`. You need Python 3.10 or newer installed.

- **First run:** creates the `venv` folder, installs the packages, sets up the database,
  adds the sample menu and creates an admin login. Takes about a minute.
- **Every run after that:** applies any new migrations and starts the site straight away.

The browser opens at http://127.0.0.1:8000 on its own. The admin is at
http://127.0.0.1:8000/admin with username `admin` and password `admin12345`.
To stop the site, press Ctrl+C in the black window.

Your menu changes and orders are kept between runs. To start from scratch, delete `db.sqlite3`.
If you add a package to `requirements.txt`, delete the `venv` folder so the next run reinstalls everything.

## Run it by hand (Mac, Linux or Windows)

```bash
python -m venv venv
# Windows: venv\Scripts\activate    Mac/Linux: source venv/bin/activate
pip install -r requirements.txt

python manage.py migrate
python manage.py seed_menu --if-empty   # loads 13 sample menu items
python manage.py create_demo_admin      # admin / admin12345
python manage.py runserver
```

Run the tests with `python manage.py test`.

## Try the whole flow

1. Add a few items from the menu and place an order.
2. Keep the order page open.
3. In the admin, go to Orders and change its status to "Preparing", then click Save.
4. Within 30 seconds the order page moves to the next step.

## Project layout

```
config/            settings and main URLs. Shop name, hours, delivery fee are in settings.py (SHOP)
menu/              Category and MenuItem models, home and menu pages, seed_menu command
orders/            Order and OrderItem models, session cart (cart.py), checkout, order tracking
templates/         HTML templates (base.html is shared by every page)
static/css/        one stylesheet
static/fonts/      Barlow and Barlow Condensed (SIL Open Font License)
```

## How the main parts work

- **Cart (`orders/cart.py`)**: the session stores only item IDs and quantities. Prices are always
  read from the database, so a customer can't change what they pay.
- **Checkout (`orders/views.py`)**: the order and its items are saved inside `transaction.atomic()`,
  so you never get an order with missing items. Each `OrderItem` keeps a copy of the name and price,
  so old orders stay correct after the menu changes.
- **Order codes (`orders/models.py`)**: random codes instead of 1, 2, 3, so nobody can guess
  someone else's order page and see their address.
- **Redirects**: the `next` value sent with forms is checked with `url_has_allowed_host_and_scheme`
  so it can't send people to another website.

## Rebranding

Change `SHOP`, `DELIVERY_FEE` and `MIN_DELIVERY_ORDER` at the bottom of `config/settings.py`.
Colours are CSS variables at the top of `static/css/style.css`.

## Ideas to extend it

- Online card payments with Stripe Checkout
- Customer accounts with order history and "reorder"
- Menu item options (bread type, sauces, extra meat)
- A kitchen screen that lists live orders
