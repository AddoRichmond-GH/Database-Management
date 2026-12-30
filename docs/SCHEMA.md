# Addo Mart Database Notes

The application manages an existing MySQL database named `Addo_Mart_db`. The application-owned `login` table stores account identifiers, usernames, password hashes, and roles. The schema metadata in `models.py` describes the following application tables.

| Table | Purpose | Key fields described in the project |
|---|---|---|
| `Customer_information` | Customer details and account linkage | Customer ID, name, phone, email, address, login ID |
| `Employee` | Employee records | Employee ID, name, position, phone, salary |
| `Suppliers` | Supplier records | Supplier ID, supplier name, phone, email, address |
| `Products` | Product catalogue and stock | Product ID, name, category, unit price, stock quantity, supplier ID |
| `Orders` | Customer orders | Order ID, customer ID, employee ID, date, total amount |
| `OrderDetails` | Line items within orders | Detail ID, order ID, product ID, quantity, unit price, subtotal |

`models.py` stores known column names, primary-key names, foreign-key mappings, and HTML input types for the management interface. It also includes a metadata fallback that reads column information from MySQL's `information_schema`.

## Authentication Table

The `login` table contains a username, password field, and role. Current application code uses Werkzeug password hashing. During initialization, legacy plaintext password entries are upgraded to hashes. Back up the database before applying the updated application to an existing dataset.

## Relationships

The predefined metadata describes relationships from products to suppliers, orders to customers and employees, and order details to orders and products. Verify the actual database constraints before making schema migrations; the metadata file is not a substitute for inspecting the live schema.
