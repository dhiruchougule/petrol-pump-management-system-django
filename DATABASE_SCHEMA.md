# Petrol Pump Management System
## Database Schema Documentation

### 1. Project Overview

The Petrol Pump Management System is a MySQL-based database project designed to manage the operations of multiple petrol pump branches.

The system maintains information about branches, employees, customers, fuel types, suppliers, fuel storage, purchases, sales, payments, shifts, maintenance and expenses.

**Database Name:** `petrol_pump_management`  
**Database Technology:** MySQL 8.0  
**Total Tables:** 15  
**Total Sample Records:** 84

### 2. Database Tables

#### 1. branches
Stores information about all petrol pump branches.

| Column | Data Type | Key |
|---|---|---|
| branch_id | INT | PK, AUTO_INCREMENT |
| branch_name | VARCHAR(100) | |
| address | VARCHAR(255) | |
| city | VARCHAR(50) | |
| state | VARCHAR(50) | |
| contact_number | VARCHAR(15) | |

#### 2. employees
Stores employee details and their assigned branch.

| Column | Data Type | Key |
|---|---|---|
| employee_id | INT | PK, AUTO_INCREMENT |
| branch_id | INT | FK |
| employee_name | VARCHAR(100) | |
| designation | VARCHAR(50) | |
| phone | VARCHAR(15) | |
| email | VARCHAR(100) | |
| salary | DECIMAL(10,2) | |
| hire_date | DATE | |

FK: `branch_id` references `branches(branch_id)`.

#### 3. customers
Stores customer information.

| Column | Data Type | Key |
|---|---|---|
| customer_id | INT | PK, AUTO_INCREMENT |
| customer_name | VARCHAR(100) | |
| phone | VARCHAR(15) | |
| email | VARCHAR(100) | |
| address | VARCHAR(255) | |

#### 4. fuel_types
Stores the different types of fuel offered.

| Column | Data Type | Key |
|---|---|---|
| fuel_type_id | INT | PK, AUTO_INCREMENT |
| fuel_name | VARCHAR(50) | UNIQUE |
| description | VARCHAR(255) | |

Sample fuel types: Petrol, Diesel and CNG.

#### 5. suppliers
Stores details of fuel suppliers.

| Column | Data Type | Key |
|---|---|---|
| supplier_id | INT | PK, AUTO_INCREMENT |
| supplier_name | VARCHAR(100) | |
| contact_person | VARCHAR(100) | |
| phone | VARCHAR(15) | |
| email | VARCHAR(100) | |
| address | VARCHAR(255) | |

#### 6. fuel_tanks
Stores fuel tank details for each branch.

| Column | Data Type | Key |
|---|---|---|
| tank_id | INT | PK, AUTO_INCREMENT |
| branch_id | INT | FK |
| fuel_type_id | INT | FK |
| tank_number | VARCHAR(20) | |
| capacity | DECIMAL(12,2) | |
| current_stock | DECIMAL(12,2) | |

Foreign Keys:
- `branch_id` → `branches(branch_id)`
- `fuel_type_id` → `fuel_types(fuel_type_id)`

Unique constraint: `(branch_id, tank_number)`.

#### 7. fuel_pumps
Stores information about fuel dispensing pumps.

| Column | Data Type | Key |
|---|---|---|
| pump_id | INT | PK, AUTO_INCREMENT |
| branch_id | INT | FK |
| tank_id | INT | FK |
| pump_number | VARCHAR(20) | |
| pump_status | VARCHAR(30) | |

Foreign Keys:
- `branch_id` → `branches(branch_id)`
- `tank_id` → `fuel_tanks(tank_id)`

Unique constraint: `(branch_id, pump_number)`.

#### 8. shifts
Stores employee shift schedules.

| Column | Data Type | Key |
|---|---|---|
| shift_id | INT | PK, AUTO_INCREMENT |
| branch_id | INT | FK |
| employee_id | INT | FK |
| shift_date | DATE | |
| start_time | TIME | |
| end_time | TIME | |

Foreign Keys:
- `branch_id` → `branches(branch_id)`
- `employee_id` → `employees(employee_id)`

#### 9. fuel_purchases
Stores fuel purchase transactions from suppliers.

| Column | Data Type | Key |
|---|---|---|
| purchase_id | INT | PK, AUTO_INCREMENT |
| branch_id | INT | FK |
| supplier_id | INT | FK |
| employee_id | INT | FK, Nullable |
| purchase_date | DATE | |
| invoice_number | VARCHAR(50) | |
| total_amount | DECIMAL(12,2) | |

Foreign Keys:
- `branch_id` → `branches(branch_id)`
- `supplier_id` → `suppliers(supplier_id)`
- `employee_id` → `employees(employee_id)`

#### 10. purchase_details
Stores individual fuel items included in each purchase.

| Column | Data Type | Key |
|---|---|---|
| purchase_detail_id | INT | PK, AUTO_INCREMENT |
| purchase_id | INT | FK |
| fuel_type_id | INT | FK |
| tank_id | INT | FK |
| quantity | DECIMAL(12,2) | |
| unit_price | DECIMAL(10,2) | |
| total_price | DECIMAL(12,2) | |

Foreign Keys:
- `purchase_id` → `fuel_purchases(purchase_id)`
- `fuel_type_id` → `fuel_types(fuel_type_id)`
- `tank_id` → `fuel_tanks(tank_id)`

#### 11. fuel_sales
Stores fuel sales transactions.

| Column | Data Type | Key |
|---|---|---|
| sale_id | INT | PK, AUTO_INCREMENT |
| branch_id | INT | FK |
| customer_id | INT | FK, Nullable |
| employee_id | INT | FK, Nullable |
| pump_id | INT | FK |
| shift_id | INT | FK, Nullable |
| sale_date | DATETIME | |
| total_amount | DECIMAL(12,2) | |

Foreign Keys:
- `branch_id` → `branches(branch_id)`
- `customer_id` → `customers(customer_id)`
- `employee_id` → `employees(employee_id)`
- `pump_id` → `fuel_pumps(pump_id)`
- `shift_id` → `shifts(shift_id)`

#### 12. sale_details
Stores the individual fuel items included in each sale.

| Column | Data Type | Key |
|---|---|---|
| sale_detail_id | INT | PK, AUTO_INCREMENT |
| sale_id | INT | FK |
| fuel_type_id | INT | FK |
| quantity | DECIMAL(12,2) | |
| unit_price | DECIMAL(10,2) | |
| total_price | DECIMAL(12,2) | |

Foreign Keys:
- `sale_id` → `fuel_sales(sale_id)`
- `fuel_type_id` → `fuel_types(fuel_type_id)`

#### 13. payments
Stores payment information for sales.

| Column | Data Type | Key |
|---|---|---|
| payment_id | INT | PK, AUTO_INCREMENT |
| sale_id | INT | FK |
| payment_method | VARCHAR(30) | |
| amount | DECIMAL(12,2) | |
| payment_date | DATETIME | |
| transaction_reference | VARCHAR(100) | |

FK: `sale_id` → `fuel_sales(sale_id)`.

#### 14. maintenance
Stores maintenance and repair activities.

| Column | Data Type | Key |
|---|---|---|
| maintenance_id | INT | PK, AUTO_INCREMENT |
| branch_id | INT | FK |
| pump_id | INT | FK, Nullable |
| employee_id | INT | FK, Nullable |
| maintenance_date | DATE | |
| maintenance_type | VARCHAR(100) | |
| description | VARCHAR(255) | |
| cost | DECIMAL(10,2) | |
| maintenance_status | VARCHAR(30) | |

Foreign Keys:
- `branch_id` → `branches(branch_id)`
- `pump_id` → `fuel_pumps(pump_id)`
- `employee_id` → `employees(employee_id)`

#### 15. expenses
Stores operational expenses of each branch.

| Column | Data Type | Key |
|---|---|---|
| expense_id | INT | PK, AUTO_INCREMENT |
| branch_id | INT | FK |
| employee_id | INT | FK, Nullable |
| expense_category | VARCHAR(100) | |
| amount | DECIMAL(12,2) | |
| expense_date | DATE | |
| description | VARCHAR(255) | |

Foreign Keys:
- `branch_id` → `branches(branch_id)`
- `employee_id` → `employees(employee_id)`

### 3. Table Relationships

The following relationships are defined through foreign keys:

| Parent Table | Child Table | Relationship |
|---|---|---|
| branches | employees | One-to-Many |
| branches | fuel_tanks | One-to-Many |
| branches | fuel_pumps | One-to-Many |
| branches | shifts | One-to-Many |
| branches | fuel_purchases | One-to-Many |
| branches | fuel_sales | One-to-Many |
| branches | maintenance | One-to-Many |
| branches | expenses | One-to-Many |
| fuel_types | fuel_tanks | One-to-Many |
| fuel_types | purchase_details | One-to-Many |
| fuel_types | sale_details | One-to-Many |
| suppliers | fuel_purchases | One-to-Many |
| employees | shifts | One-to-Many |
| employees | fuel_purchases | One-to-Many |
| employees | fuel_sales | One-to-Many |
| employees | maintenance | One-to-Many |
| employees | expenses | One-to-Many |
| fuel_tanks | fuel_pumps | One-to-Many |
| fuel_tanks | purchase_details | One-to-Many |
| fuel_pumps | fuel_sales | One-to-Many |
| fuel_pumps | maintenance | One-to-Many |
| fuel_purchases | purchase_details | One-to-Many |
| customers | fuel_sales | One-to-Many |
| shifts | fuel_sales | One-to-Many |
| fuel_sales | sale_details | One-to-Many |
| fuel_sales | payments | One-to-Many |

**Note:** One-to-Many means one record in the parent table can be associated with multiple records in the child table. A nullable foreign key means that the relationship is optional for that particular record.

### 4. Sample Data Summary

| Table | Number of Records |
|---|---:|
| branches | 3 |
| employees | 9 |
| customers | 9 |
| fuel_types | 3 |
| suppliers | 3 |
| fuel_tanks | 6 |
| fuel_pumps | 6 |
| shifts | 9 |
| fuel_purchases | 3 |
| purchase_details | 6 |
| fuel_sales | 6 |
| sale_details | 6 |
| payments | 6 |
| maintenance | 3 |
| expenses | 6 |
| **Total** | **84** |

### 5. Main Features

1. Management of multiple petrol pump branches.
2. Employee and customer record management.
3. Fuel type and tank management.
4. Fuel pump monitoring.
5. Supplier and fuel purchase management.
6. Fuel sales and payment tracking.
7. Employee shift scheduling.
8. Maintenance and repair tracking.
9. Branch-wise expense management.

### 6. Technologies Used

- MySQL 8.0
- SQL (Structured Query Language)
- MySQL Command Line Client

### 7. Project Conclusion

The Petrol Pump Management System provides a structured database solution for managing multiple petrol pump branches. It organizes operational information using relational tables and foreign key constraints, making it easier to maintain, retrieve and manage records.

The project demonstrates practical implementation of database concepts such as primary keys, foreign keys, relationships, constraints, data insertion and SQL queries.
