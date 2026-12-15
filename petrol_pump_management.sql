-- MySQL dump 10.13  Distrib 8.0.45, for Win64 (x86_64)
--
-- Host: 127.0.0.1    Database: petrol_pump_management
-- ------------------------------------------------------
-- Server version	8.0.45

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Current Database: `petrol_pump_management`
--

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `petrol_pump_management` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;

USE `petrol_pump_management`;

--
-- Table structure for table `branches`
--

DROP TABLE IF EXISTS `branches`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `branches` (
  `branch_id` int NOT NULL AUTO_INCREMENT,
  `branch_name` varchar(100) NOT NULL,
  `address` varchar(255) NOT NULL,
  `city` varchar(50) NOT NULL,
  `state` varchar(50) NOT NULL,
  `contact_number` varchar(15) DEFAULT NULL,
  PRIMARY KEY (`branch_id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `branches`
--

LOCK TABLES `branches` WRITE;
/*!40000 ALTER TABLE `branches` DISABLE KEYS */;
INSERT INTO `branches` VALUES (1,'Kharghar Petrol Pump','Utsav Chowk, Kharghar','Navi Mumbai','Maharashtra','9876543210'),(2,'Sion Petrol Pump','Sion Highway','Mumbai','Maharashtra','7894561230'),(3,'Dadar Petrol Pump','Dadar Market','Mumbai','Maharashtra','8796512340');
/*!40000 ALTER TABLE `branches` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `customers`
--

DROP TABLE IF EXISTS `customers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `customers` (
  `customer_id` int NOT NULL AUTO_INCREMENT,
  `customer_name` varchar(100) NOT NULL,
  `phone` varchar(15) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `address` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`customer_id`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `customers`
--

LOCK TABLES `customers` WRITE;
/*!40000 ALTER TABLE `customers` DISABLE KEYS */;
INSERT INTO `customers` VALUES (1,'Aditya Chiluka','9876541001','aditya@gmail.com','Kharghar, Navi Mumbai'),(2,'Rohan Kedare','9878478441','rohan@gmail.com','Vashi, Navi Mumbai'),(3,'Arnav Kadam','7894516584','arnav@gmail.com','Belapur, Navi Mumbai'),(4,'Devesh Chate','7894215564','devesh@gmail.com','Dadar, Mumbai'),(5,'Mihir Kokne','8711235564','mihir@gmail.com','Mahim, Mumbai'),(6,'Parth Sukane','9898265754','parth@gmail.com','Sion, Mumbai'),(7,'Vedant Wagh','9874156134','vedant@gmail.com','Sion, Mumbai'),(8,'Sam Fernandes','8744101368','sam@gmail.com','Dharavi, Mumbai'),(9,'Yogesh Banerjee','8798154211','yogesh@gmail.com','Matunga, Mumbai');
/*!40000 ALTER TABLE `customers` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `employees`
--

DROP TABLE IF EXISTS `employees`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `employees` (
  `employee_id` int NOT NULL AUTO_INCREMENT,
  `branch_id` int NOT NULL,
  `employee_name` varchar(100) NOT NULL,
  `designation` varchar(50) DEFAULT NULL,
  `phone` varchar(15) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `salary` decimal(10,2) DEFAULT NULL,
  `hire_date` date DEFAULT NULL,
  PRIMARY KEY (`employee_id`),
  KEY `branch_id` (`branch_id`),
  CONSTRAINT `employees_ibfk_1` FOREIGN KEY (`branch_id`) REFERENCES `branches` (`branch_id`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `employees`
--

LOCK TABLES `employees` WRITE;
/*!40000 ALTER TABLE `employees` DISABLE KEYS */;
INSERT INTO `employees` VALUES (1,1,'Dhiraj Chougule','Manager','9876500001','dhiraj@gmail.com',75000.00,'2022-01-10'),(2,1,'Pratik Chavan','Fuel Attendant','7846951323','pratik@gmail.com',45000.00,'2024-01-22'),(3,1,'Ayush Dhanje','Cashier','7851651653','ayush@gmail.com',30000.00,'2025-09-20'),(4,2,'Girish Deshmukh','Manager','9155161514','girish@gmail.com',85000.00,'2021-11-12'),(5,2,'Gandharva Kudalkar','Fuel Attendant','9444489234','gandharva@gmail.com',40000.00,'2025-12-31'),(6,2,'Saurabh Kolekar','Cashier','7858451321','saurabh@gmail.com',30000.00,'2026-09-22'),(7,3,'Vedant Bagwe','Manager','7481568654','vedant@gmail.com',50000.00,'2021-11-11'),(8,3,'Viraj Kulkarni','Fuel Attendant','9525522234','viraj@gmail.com',40000.00,'2025-08-17'),(9,3,'Sachin Andhale','Cashier','778215478','sachin@gmail.com',35000.00,'2024-11-19');
/*!40000 ALTER TABLE `employees` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `expenses`
--

DROP TABLE IF EXISTS `expenses`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `expenses` (
  `expense_id` int NOT NULL AUTO_INCREMENT,
  `branch_id` int NOT NULL,
  `employee_id` int DEFAULT NULL,
  `expense_category` varchar(100) NOT NULL,
  `amount` decimal(12,2) NOT NULL,
  `expense_date` date NOT NULL,
  `description` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`expense_id`),
  KEY `branch_id` (`branch_id`),
  KEY `employee_id` (`employee_id`),
  CONSTRAINT `expenses_ibfk_1` FOREIGN KEY (`branch_id`) REFERENCES `branches` (`branch_id`),
  CONSTRAINT `expenses_ibfk_2` FOREIGN KEY (`employee_id`) REFERENCES `employees` (`employee_id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `expenses`
--

LOCK TABLES `expenses` WRITE;
/*!40000 ALTER TABLE `expenses` DISABLE KEYS */;
INSERT INTO `expenses` VALUES (1,1,1,'Electricity Bill',8000.00,'2026-12-05','Monthly electricity bill for Kharghar branch'),(2,1,1,'Cleaning',2000.00,'2026-12-05','Cleaning and housekeeping expenses'),(3,2,4,'Electricity Bill',7500.00,'2026-12-05','Monthly electricity bill for Sion branch'),(4,2,4,'Office Supplies',1500.00,'2026-12-05','Purchase of office stationery and supplies'),(5,3,7,'Electricity Bill',8500.00,'2026-12-05','Monthly electricity bill for Dadar branch'),(6,3,7,'Water Bill',1200.00,'2026-12-05','Water supply charges for Dadar branch');
/*!40000 ALTER TABLE `expenses` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `fuel_pumps`
--

DROP TABLE IF EXISTS `fuel_pumps`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `fuel_pumps` (
  `pump_id` int NOT NULL AUTO_INCREMENT,
  `branch_id` int NOT NULL,
  `tank_id` int NOT NULL,
  `pump_number` varchar(20) NOT NULL,
  `pump_status` varchar(30) DEFAULT 'Active',
  PRIMARY KEY (`pump_id`),
  UNIQUE KEY `branch_id` (`branch_id`,`pump_number`),
  KEY `tank_id` (`tank_id`),
  CONSTRAINT `fuel_pumps_ibfk_1` FOREIGN KEY (`branch_id`) REFERENCES `branches` (`branch_id`),
  CONSTRAINT `fuel_pumps_ibfk_2` FOREIGN KEY (`tank_id`) REFERENCES `fuel_tanks` (`tank_id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `fuel_pumps`
--

LOCK TABLES `fuel_pumps` WRITE;
/*!40000 ALTER TABLE `fuel_pumps` DISABLE KEYS */;
INSERT INTO `fuel_pumps` VALUES (1,1,1,'KH-PUMP01','Active'),(2,1,2,'KH-PUMP02','Active'),(3,2,3,'SI-PUMP01','Active'),(4,2,4,'SI-PUMP02','Active'),(5,3,5,'DA-PUMP01','Active'),(6,3,6,'DA-PUMP02','Active');
/*!40000 ALTER TABLE `fuel_pumps` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `fuel_purchases`
--

DROP TABLE IF EXISTS `fuel_purchases`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `fuel_purchases` (
  `purchase_id` int NOT NULL AUTO_INCREMENT,
  `branch_id` int NOT NULL,
  `supplier_id` int NOT NULL,
  `employee_id` int DEFAULT NULL,
  `purchase_date` date NOT NULL,
  `invoice_number` varchar(50) DEFAULT NULL,
  `total_amount` decimal(12,2) NOT NULL,
  PRIMARY KEY (`purchase_id`),
  KEY `branch_id` (`branch_id`),
  KEY `supplier_id` (`supplier_id`),
  KEY `employee_id` (`employee_id`),
  CONSTRAINT `fuel_purchases_ibfk_1` FOREIGN KEY (`branch_id`) REFERENCES `branches` (`branch_id`),
  CONSTRAINT `fuel_purchases_ibfk_2` FOREIGN KEY (`supplier_id`) REFERENCES `suppliers` (`supplier_id`),
  CONSTRAINT `fuel_purchases_ibfk_3` FOREIGN KEY (`employee_id`) REFERENCES `employees` (`employee_id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `fuel_purchases`
--

LOCK TABLES `fuel_purchases` WRITE;
/*!40000 ALTER TABLE `fuel_purchases` DISABLE KEYS */;
INSERT INTO `fuel_purchases` VALUES (1,1,1,1,'2026-12-01','IOC-KH-001',500000.00),(2,2,2,4,'2026-12-02','BPCL-SI-001',450000.00),(3,3,3,7,'2026-12-03','HPCL-DA-001',550000.00);
/*!40000 ALTER TABLE `fuel_purchases` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `fuel_sales`
--

DROP TABLE IF EXISTS `fuel_sales`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `fuel_sales` (
  `sale_id` int NOT NULL AUTO_INCREMENT,
  `branch_id` int NOT NULL,
  `customer_id` int DEFAULT NULL,
  `employee_id` int DEFAULT NULL,
  `pump_id` int NOT NULL,
  `shift_id` int DEFAULT NULL,
  `sale_date` datetime NOT NULL,
  `total_amount` decimal(12,2) NOT NULL,
  PRIMARY KEY (`sale_id`),
  KEY `branch_id` (`branch_id`),
  KEY `customer_id` (`customer_id`),
  KEY `employee_id` (`employee_id`),
  KEY `pump_id` (`pump_id`),
  KEY `shift_id` (`shift_id`),
  CONSTRAINT `fuel_sales_ibfk_1` FOREIGN KEY (`branch_id`) REFERENCES `branches` (`branch_id`),
  CONSTRAINT `fuel_sales_ibfk_2` FOREIGN KEY (`customer_id`) REFERENCES `customers` (`customer_id`),
  CONSTRAINT `fuel_sales_ibfk_3` FOREIGN KEY (`employee_id`) REFERENCES `employees` (`employee_id`),
  CONSTRAINT `fuel_sales_ibfk_4` FOREIGN KEY (`pump_id`) REFERENCES `fuel_pumps` (`pump_id`),
  CONSTRAINT `fuel_sales_ibfk_5` FOREIGN KEY (`shift_id`) REFERENCES `shifts` (`shift_id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `fuel_sales`
--

LOCK TABLES `fuel_sales` WRITE;
/*!40000 ALTER TABLE `fuel_sales` DISABLE KEYS */;
INSERT INTO `fuel_sales` VALUES (1,1,1,2,1,1,'2026-12-01 08:30:00',2000.00),(2,1,2,2,2,1,'2026-12-01 10:15:00',1800.00),(3,2,4,5,3,4,'2026-12-02 09:00:00',2500.00),(4,2,6,5,4,4,'2026-12-02 11:30:00',1500.30),(5,3,7,8,5,7,'2026-12-03 08:45:00',2200.00),(6,3,9,8,6,7,'2026-12-03 12:00:00',2999.70);
/*!40000 ALTER TABLE `fuel_sales` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `fuel_tanks`
--

DROP TABLE IF EXISTS `fuel_tanks`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `fuel_tanks` (
  `tank_id` int NOT NULL AUTO_INCREMENT,
  `branch_id` int NOT NULL,
  `fuel_type_id` int NOT NULL,
  `tank_number` varchar(20) NOT NULL,
  `capacity` decimal(12,2) NOT NULL,
  `current_stock` decimal(12,2) DEFAULT '0.00',
  PRIMARY KEY (`tank_id`),
  UNIQUE KEY `branch_id` (`branch_id`,`tank_number`),
  KEY `fuel_type_id` (`fuel_type_id`),
  CONSTRAINT `fuel_tanks_ibfk_1` FOREIGN KEY (`branch_id`) REFERENCES `branches` (`branch_id`),
  CONSTRAINT `fuel_tanks_ibfk_2` FOREIGN KEY (`fuel_type_id`) REFERENCES `fuel_types` (`fuel_type_id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `fuel_tanks`
--

LOCK TABLES `fuel_tanks` WRITE;
/*!40000 ALTER TABLE `fuel_tanks` DISABLE KEYS */;
INSERT INTO `fuel_tanks` VALUES (1,1,1,'KH-P01',20000.00,15000.00),(2,1,2,'KH-D01',15000.00,10000.00),(3,2,1,'SI-P01',20000.00,14000.00),(4,2,2,'SI-D01',15000.00,9000.00),(5,3,1,'DA-P01',20000.00,16000.00),(6,3,2,'DA-D01',15000.00,11000.00);
/*!40000 ALTER TABLE `fuel_tanks` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `fuel_types`
--

DROP TABLE IF EXISTS `fuel_types`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `fuel_types` (
  `fuel_type_id` int NOT NULL AUTO_INCREMENT,
  `fuel_name` varchar(50) NOT NULL,
  `description` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`fuel_type_id`),
  UNIQUE KEY `fuel_name` (`fuel_name`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `fuel_types`
--

LOCK TABLES `fuel_types` WRITE;
/*!40000 ALTER TABLE `fuel_types` DISABLE KEYS */;
INSERT INTO `fuel_types` VALUES (1,'Petrol','Regular unleaded petrol'),(2,'Diesel','Automotive diesel fuel'),(3,'CNG','Compressed Natural Gas');
/*!40000 ALTER TABLE `fuel_types` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `maintenance`
--

DROP TABLE IF EXISTS `maintenance`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `maintenance` (
  `maintenance_id` int NOT NULL AUTO_INCREMENT,
  `branch_id` int NOT NULL,
  `pump_id` int DEFAULT NULL,
  `employee_id` int DEFAULT NULL,
  `maintenance_date` date NOT NULL,
  `maintenance_type` varchar(100) DEFAULT NULL,
  `description` varchar(255) DEFAULT NULL,
  `cost` decimal(10,2) DEFAULT NULL,
  `maintenance_status` varchar(30) DEFAULT NULL,
  PRIMARY KEY (`maintenance_id`),
  KEY `branch_id` (`branch_id`),
  KEY `pump_id` (`pump_id`),
  KEY `employee_id` (`employee_id`),
  CONSTRAINT `maintenance_ibfk_1` FOREIGN KEY (`branch_id`) REFERENCES `branches` (`branch_id`),
  CONSTRAINT `maintenance_ibfk_2` FOREIGN KEY (`pump_id`) REFERENCES `fuel_pumps` (`pump_id`),
  CONSTRAINT `maintenance_ibfk_3` FOREIGN KEY (`employee_id`) REFERENCES `employees` (`employee_id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `maintenance`
--

LOCK TABLES `maintenance` WRITE;
/*!40000 ALTER TABLE `maintenance` DISABLE KEYS */;
INSERT INTO `maintenance` VALUES (1,1,1,1,'2026-12-04','Pump Servicing','Routine servicing of petrol dispensing pump',5000.00,'Completed'),(2,2,3,4,'2026-12-04','Equipment Repair','Repair of fuel dispensing equipment',3500.00,'Completed'),(3,3,5,7,'2026-12-05','Electrical Maintenance','Inspection and repair of electrical connections',4500.00,'Pending');
/*!40000 ALTER TABLE `maintenance` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `payments`
--

DROP TABLE IF EXISTS `payments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `payments` (
  `payment_id` int NOT NULL AUTO_INCREMENT,
  `sale_id` int NOT NULL,
  `payment_method` varchar(30) NOT NULL,
  `amount` decimal(12,2) NOT NULL,
  `payment_date` datetime NOT NULL,
  `transaction_reference` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`payment_id`),
  KEY `sale_id` (`sale_id`),
  CONSTRAINT `payments_ibfk_1` FOREIGN KEY (`sale_id`) REFERENCES `fuel_sales` (`sale_id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `payments`
--

LOCK TABLES `payments` WRITE;
/*!40000 ALTER TABLE `payments` DISABLE KEYS */;
INSERT INTO `payments` VALUES (1,1,'UPI',2000.00,'2026-12-01 08:31:00','UPI-KH-001'),(2,2,'Cash',1800.00,'2026-12-01 10:16:00',NULL),(3,3,'Debit Card',2500.00,'2026-12-02 09:01:00','CARD-SI-001'),(4,4,'UPI',1500.30,'2026-12-02 11:31:00','UPI-SI-002'),(5,5,'Cash',2200.00,'2026-12-03 08:46:00',NULL),(6,6,'Credit Card',2999.70,'2026-12-03 12:01:00','CARD-DA-001');
/*!40000 ALTER TABLE `payments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `purchase_details`
--

DROP TABLE IF EXISTS `purchase_details`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `purchase_details` (
  `purchase_detail_id` int NOT NULL AUTO_INCREMENT,
  `purchase_id` int NOT NULL,
  `fuel_type_id` int NOT NULL,
  `tank_id` int NOT NULL,
  `quantity` decimal(12,2) NOT NULL,
  `unit_price` decimal(10,2) NOT NULL,
  `total_price` decimal(12,2) NOT NULL,
  PRIMARY KEY (`purchase_detail_id`),
  KEY `purchase_id` (`purchase_id`),
  KEY `fuel_type_id` (`fuel_type_id`),
  KEY `tank_id` (`tank_id`),
  CONSTRAINT `purchase_details_ibfk_1` FOREIGN KEY (`purchase_id`) REFERENCES `fuel_purchases` (`purchase_id`),
  CONSTRAINT `purchase_details_ibfk_2` FOREIGN KEY (`fuel_type_id`) REFERENCES `fuel_types` (`fuel_type_id`),
  CONSTRAINT `purchase_details_ibfk_3` FOREIGN KEY (`tank_id`) REFERENCES `fuel_tanks` (`tank_id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `purchase_details`
--

LOCK TABLES `purchase_details` WRITE;
/*!40000 ALTER TABLE `purchase_details` DISABLE KEYS */;
INSERT INTO `purchase_details` VALUES (1,1,1,1,3200.00,100.00,320000.00),(2,1,2,2,2000.00,90.00,180000.00),(3,2,1,3,2700.00,100.00,270000.00),(4,2,2,4,2000.00,90.00,180000.00),(5,3,1,5,3700.00,100.00,370000.00),(6,3,2,6,2000.00,90.00,180000.00);
/*!40000 ALTER TABLE `purchase_details` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `sale_details`
--

DROP TABLE IF EXISTS `sale_details`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sale_details` (
  `sale_detail_id` int NOT NULL AUTO_INCREMENT,
  `sale_id` int NOT NULL,
  `fuel_type_id` int NOT NULL,
  `quantity` decimal(12,2) NOT NULL,
  `unit_price` decimal(10,2) NOT NULL,
  `total_price` decimal(12,2) NOT NULL,
  PRIMARY KEY (`sale_detail_id`),
  KEY `sale_id` (`sale_id`),
  KEY `fuel_type_id` (`fuel_type_id`),
  CONSTRAINT `sale_details_ibfk_1` FOREIGN KEY (`sale_id`) REFERENCES `fuel_sales` (`sale_id`),
  CONSTRAINT `sale_details_ibfk_2` FOREIGN KEY (`fuel_type_id`) REFERENCES `fuel_types` (`fuel_type_id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `sale_details`
--

LOCK TABLES `sale_details` WRITE;
/*!40000 ALTER TABLE `sale_details` DISABLE KEYS */;
INSERT INTO `sale_details` VALUES (1,1,1,20.00,100.00,2000.00),(2,2,2,20.00,90.00,1800.00),(3,3,1,25.00,100.00,2500.00),(4,4,2,16.67,90.00,1500.30),(5,5,1,22.00,100.00,2200.00),(6,6,2,33.33,90.00,2999.70);
/*!40000 ALTER TABLE `sale_details` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `shifts`
--

DROP TABLE IF EXISTS `shifts`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `shifts` (
  `shift_id` int NOT NULL AUTO_INCREMENT,
  `branch_id` int NOT NULL,
  `employee_id` int NOT NULL,
  `shift_date` date NOT NULL,
  `start_time` time NOT NULL,
  `end_time` time NOT NULL,
  PRIMARY KEY (`shift_id`),
  KEY `branch_id` (`branch_id`),
  KEY `employee_id` (`employee_id`),
  CONSTRAINT `shifts_ibfk_1` FOREIGN KEY (`branch_id`) REFERENCES `branches` (`branch_id`),
  CONSTRAINT `shifts_ibfk_2` FOREIGN KEY (`employee_id`) REFERENCES `employees` (`employee_id`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `shifts`
--

LOCK TABLES `shifts` WRITE;
/*!40000 ALTER TABLE `shifts` DISABLE KEYS */;
INSERT INTO `shifts` VALUES (1,1,1,'2026-12-01','06:00:00','14:00:00'),(2,1,2,'2026-12-01','06:00:00','14:00:00'),(3,1,3,'2026-12-01','14:00:00','22:00:00'),(4,2,4,'2026-12-02','06:00:00','14:00:00'),(5,2,5,'2026-12-02','06:00:00','14:00:00'),(6,2,6,'2026-12-02','14:00:00','22:00:00'),(7,3,7,'2026-12-03','06:00:00','14:00:00'),(8,3,8,'2026-12-03','06:00:00','14:00:00'),(9,3,9,'2026-12-03','14:00:00','22:00:00');
/*!40000 ALTER TABLE `shifts` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `suppliers`
--

DROP TABLE IF EXISTS `suppliers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `suppliers` (
  `supplier_id` int NOT NULL AUTO_INCREMENT,
  `supplier_name` varchar(100) NOT NULL,
  `contact_person` varchar(100) DEFAULT NULL,
  `phone` varchar(15) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `address` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`supplier_id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `suppliers`
--

LOCK TABLES `suppliers` WRITE;
/*!40000 ALTER TABLE `suppliers` DISABLE KEYS */;
INSERT INTO `suppliers` VALUES (1,'Indian Oil Corporation','Anish Jadhav','9876501101','ioc@gmail.com','Mumbai, Maharashtra'),(2,'Bharat Petroleum','Taarak Mehta','9859511032','bpcl@gmail.com','Mumbai, Maharashtra'),(3,'Hindustan Petroleum','Atmaram Bhide','9884112325','hpcl@gmail.com','Mumbai, Maharashtra');
/*!40000 ALTER TABLE `suppliers` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-06 13:54:02
