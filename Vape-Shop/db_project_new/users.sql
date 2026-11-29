-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Nov 29, 2026 at 12:21 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `cz_v1`
--

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `user_id` bigint(20) NOT NULL,
  `username` varchar(64) NOT NULL DEFAULT '',
  `name` varchar(80) NOT NULL DEFAULT '',
  `telegram` varchar(64) NOT NULL DEFAULT '',
  `language_code` varchar(5) NOT NULL DEFAULT 'en',
  `form_data` longtext NOT NULL,
  `active_promocodes` longtext NOT NULL,
  `used_promocodes` longtext NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`user_id`, `username`, `name`, `telegram`, `language_code`, `form_data`, `active_promocodes`, `used_promocodes`, `created_at`, `updated_at`) VALUES
(5076205351, 'progyark', '', '', 'ru', '{\"form_completed\":false,\"name\":\"\",\"telegram\":\"\",\"phone\":\"-\",\"email\":\"-\",\"delivery_method_key\":\"\",\"delivery_method\":\"-\",\"address\":\"-\",\"locker_address\":\"-\",\"first_name\":\"-\",\"last_name\":\"-\",\"last_order_time\":0.0}', '[]', '[]', '2026-11-29 11:11:35', '2026-11-29 11:18:19');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`user_id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
