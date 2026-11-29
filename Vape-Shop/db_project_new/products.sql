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
-- Table structure for table `products`
--

CREATE TABLE `products` (
  `id` bigint(20) NOT NULL,
  `description` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci DEFAULT NULL,
  `category` varchar(64) DEFAULT NULL,
  `price` decimal(10,2) NOT NULL,
  `img` varchar(500) DEFAULT 'data/images/example.jpg',
  `is_discount` tinyint(1) DEFAULT 0,
  `discount_price` decimal(10,2) DEFAULT NULL,
  `rank` int(11) DEFAULT 0,
  `quantity` int(11) DEFAULT 0,
  `upload_date` datetime DEFAULT current_timestamp(),
  `active` tinyint(1) DEFAULT 1,
  `sku` varchar(64) DEFAULT NULL
) ;

--
-- Dumping data for table `products`
--

INSERT INTO `products` (`id`, `description`, `category`, `price`, `img`, `is_discount`, `discount_price`, `rank`, `quantity`, `upload_date`, `active`, `sku`) VALUES
(1, 'Vozol Salt Prime - Watermelon Bubble Gum', 'liquids', 45.00, 'data/images/products/liquids/vozol_sp_wbg.jpg', 0, NULL, 9, 1, '2026-03-24 13:49:49', 1, 'LIQ001'),
(2, 'Vozol Salt Prime - Mint Ice', 'liquids', 45.00, 'data/images/products/liquids/vozol_sp_mi.jpg', 0, NULL, 9, 1, '2026-03-24 13:49:49', 1, 'LIQ002'),
(3, 'Vozol Salt Prime - Mixed Berries', 'liquids', 45.00, 'data/images/products/liquids/vozol_sp_mb.jpg', 0, NULL, 9, 1, '2026-03-24 13:49:49', 1, 'LIQ003'),
(4, 'Vozol Salt Prime - Blueberry Ice', 'liquids', 45.00, 'data/images/products/liquids/vozol_sp_bbi.jpg', 0, NULL, 9, 0, '2026-03-24 13:49:49', 1, 'LIQ004'),
(5, 'Vozol Salt Prime - Purple Candy', 'liquids', 45.00, 'data/images/products/liquids/vozol_sp_pc.jpg', 0, NULL, 9, 3, '2026-03-24 13:49:49', 1, 'LIQ005'),
(6, 'Vozol Salt - Blue Razz Lemon', 'liquids', 45.00, 'data/images/products/liquids/vozol_s_brl.jpg', 0, NULL, 9, 2, '2026-03-24 13:49:49', 1, 'LIQ006'),
(7, 'ELF LIQ - Pina Colada', 'liquids', 45.00, 'data/images/products/liquids/elfliq_pc.jpg', 0, NULL, 10, 2, '2026-03-24 13:49:49', 1, 'LIQ007'),
(8, 'ELF LIQ - Strawberry Kiwi', 'liquids', 45.00, 'data/images/products/liquids/elfliq_sk.jpg', 0, NULL, 10, 2, '2026-03-24 13:49:49', 1, 'LIQ008'),
(9, 'ELF LIQ - Cherry Cola', 'liquids', 45.00, 'data/images/products/liquids/elfliq_cc.jpg', 0, NULL, 10, 1, '2026-03-24 13:49:49', 1, 'LIQ009'),
(10, 'ELF LIQ - Cola', 'liquids', 45.00, 'data/images/products/liquids/elfliq_c.jpg', 0, NULL, 10, 2, '2026-03-24 13:49:49', 1, 'LIQ010'),
(11, 'ELF LIQ - Cherry Lemon Peach', 'liquids', 45.00, 'data/images/products/liquids/elfliq_clp.jpg', 0, NULL, 10, 1, '2026-03-24 13:49:49', 1, 'LIQ011'),
(12, 'ELF LIQ - Jasmine Raspberry', 'liquids', 45.00, 'data/images/products/liquids/elfliq_jr.jpg', 0, NULL, 10, 2, '2026-03-24 13:49:49', 1, 'LIQ012'),
(13, 'ELF LIQ - Strawberry Banana', 'liquids', 45.00, 'data/images/products/liquids/elfliq_sb.jpg', 0, NULL, 10, 1, '2026-03-24 13:49:49', 1, 'LIQ013'),
(14, 'ELF LIQ - Pink Lemonade Soda', 'liquids', 45.00, 'data/images/products/liquids/elfliq_pls.jpg', 0, NULL, 10, 2, '2026-03-24 13:49:49', 1, 'LIQ014'),
(15, 'ELF LIQ - Grape Cherry', 'liquids', 45.00, 'data/images/products/liquids/elfliq_gc.jpg', 0, NULL, 10, 0, '2026-03-24 13:49:49', 1, 'LIQ015'),
(16, 'ELF LIQ - ElfBull Ice', 'liquids', 45.00, 'data/images/products/liquids/elfliq_ebi.jpg', 0, NULL, 10, 1, '2026-03-24 13:49:49', 1, 'LIQ016'),
(17, 'ELF LIQ - Peach Ice', 'liquids', 45.00, 'data/images/products/liquids/elfliq_pi.jpg', 0, 35.00, 10, 1, '2026-03-24 13:49:49', 1, 'LIQ017'),
(18, 'Vaporesso XROS Corex 2.0 3ml 0,8 ohm', 'cartridges', 25.00, 'data/images/products/cartridges/car_vaporesso_xros_06.jpg', 0, NULL, 6, 12, '2026-03-24 13:49:49', 1, 'CAR001'),
(19, 'Vaporesso XROS Corex 2.0 3ml 0,6 ohm', 'cartridges', 25.00, 'data/images/products/cartridges/car_vaporesso_xros_08.jpg', 0, NULL, 6, 12, '2026-03-24 13:49:49', 1, 'CAR002'),
(20, 'ELF LIQ - Sour Watermalon Gummy', 'liquids', 45.00, 'data/images/products/liquids/elfliq_swg.jpg', 0, NULL, 10, 1, '2026-03-27 14:04:18', 1, 'LIQ018'),
(21, 'ELF LIQ - Watermalon Cherry', 'liquids', 45.00, 'data/images/products/liquids/elfliq_wc.jpg', 0, NULL, 10, 1, '2026-03-27 14:04:18', 1, 'LIQ019'),
(22, 'ELF LIQ - Blueberry Sour Raspberry', 'liquids', 45.00, 'data/images/products/liquids/elfliq_bsr.jpg', 0, NULL, 10, 1, '2026-03-27 14:04:18', 1, 'LIQ020'),
(23, 'ELF LIQ - Apple Peach', 'liquids', 45.00, 'data/images/products/liquids/elfliq_ap.jpg', 0, NULL, 10, 1, '2026-03-27 14:04:18', 1, 'LIQ021'),
(24, 'HQD Salt - Mr Blue', 'liquids', 45.00, 'data/images/products/liquids/hqd_s_mrb.jpg', 0, NULL, 8, 1, '2026-03-27 14:04:18', 1, 'LIQ022'),
(25, 'HQD Salt - Black Dragon', 'liquids', 45.00, 'data/images/products/liquids/hqd_s_bd.jpg', 0, NULL, 8, 1, '2026-03-27 14:04:18', 1, 'LIQ023'),
(26, 'Vozol Vista 40000 - Watermelon Bubble Gum', 'disposables', 90.00, 'data/images/products/disposables/vozol_v40k_wbg.jpg', 1, 50.00, 7, 1, '2026-03-27 14:04:18', 1, 'DIS001'),
(27, 'Vozol Vista 40000 - Frozen Strawberry Kiwi', 'disposables', 90.00, 'data/images/products/disposables/vozol_v40k_sk.jpg', 1, 50.00, 7, 3, '2026-03-27 14:04:18', 1, 'DIS002'),
(28, 'Vozol Vista 40000 - Peach Berry', 'disposables', 90.00, 'data/images/products/disposables/vozol_v40k_pb.jpg', 1, 50.00, 7, 2, '2026-03-27 14:04:18', 1, 'DIS003'),
(29, 'ELF BAR GH33000 Pro - Kiwi Pineapple Peach', 'disposables', 90.00, 'data/images/products/disposables/elfbar_gh33pro_kpp.jpg', 1, 50.00, 7, 1, '2026-03-27 14:04:18', 1, 'DIS004'),
(30, 'ELF BAR GH33000 Pro - Apple Kiwi Ice', 'disposables', 90.00, 'data/images/products/disposables/elfbar_gh33pro_aki.jpg', 1, 50.00, 7, 3, '2026-03-27 14:04:18', 1, 'DIS005'),
(31, 'ELF BAR Lush King Pro - Pomegranate Burst', 'disposables', 90.00, 'data/images/products/disposables/elfbar_lkpro_pb.jpg', 1, 50.00, 7, 2, '2026-03-27 14:04:18', 1, 'DIS006'),
(32, 'ELF BAR Lush King Pro - Starfruit Grape', 'disposables', 90.00, 'data/images/products/disposables/elfbar_lkpro_sg.jpg', 1, 50.00, 7, 1, '2026-03-27 14:04:18', 1, 'DIS007'),
(33, 'ELF BAR Lush King Pro - Watermelon Ice', 'disposables', 90.00, 'data/images/products/disposables/elfbar_lkpro_wi.jpg', 1, 50.00, 7, 3, '2026-03-27 14:04:18', 1, 'DIS008');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `products`
--
ALTER TABLE `products`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `sku` (`sku`),
  ADD KEY `idx_products_active_category_rank` (`active`,`category`,`rank`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `products`
--
ALTER TABLE `products`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
