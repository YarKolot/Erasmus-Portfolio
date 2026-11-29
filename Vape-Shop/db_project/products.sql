-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Nov 29, 2026 at 11:27 AM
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
-- Database: `tg_shop`
--

-- --------------------------------------------------------

--
-- Table structure for table `products`
--

CREATE TABLE `products` (
  `id` int(11) NOT NULL,
  `category` text DEFAULT NULL,
  `price` double NOT NULL,
  `img` text DEFAULT 'data/images/example.jpg',
  `is_discount` tinyint(1) DEFAULT 0,
  `discount_price` double DEFAULT NULL,
  `rank` int(11) DEFAULT 0,
  `quantity` int(11) DEFAULT 0,
  `upload_date` datetime DEFAULT current_timestamp(),
  `active` tinyint(1) DEFAULT 1,
  `sku` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `products`
--

INSERT INTO `products` (`id`, `category`, `price`, `img`, `is_discount`, `discount_price`, `rank`, `quantity`, `upload_date`, `active`, `sku`) VALUES
(1, 'liquids', 45, 'data/images/products/liquids/vozol_sp_pc.jpg', 0, NULL, 9, 15, '2026-02-28 17:48:17', 1, 'LIQ001'),
(2, 'liquids', 45, 'data/images/products/liquids/vozol_sp_pb.jpg', 0, NULL, 9, 15, '2026-02-28 17:48:17', 1, 'LIQ002'),
(3, 'liquids', 45, 'data/images/products/liquids/vozol_sp_sai.jpg', 0, NULL, 9, 15, '2026-02-28 17:48:17', 1, 'LIQ003'),
(4, 'liquids', 45, 'data/images/products/liquids/vozol_sp_mb.jpg', 0, NULL, 9, 15, '2026-02-28 17:48:17', 1, 'LIQ004'),
(5, 'liquids', 45, 'data/images/products/liquids/vozol_sp_wb.jpg', 0, NULL, 9, 15, '2026-02-28 17:48:17', 1, 'LIQ005'),
(6, 'liquids', 45, 'data/images/products/liquids/vozol_s_l.jpg', 0, NULL, 9, 15, '2026-02-28 17:48:17', 1, 'LIQ006'),
(7, 'liquids', 45, 'data/images/products/liquids/vozol_s_bi.jpg', 0, NULL, 9, 15, '2026-02-28 17:48:17', 1, 'LIQ007'),
(8, 'liquids', 45, 'data/images/products/liquids/hqd_mrb.jpg', 0, NULL, 8, 15, '2026-02-28 17:48:17', 1, 'LIQ008'),
(9, 'liquids', 45, 'data/images/products/liquids/hqd_bd.jpg', 0, NULL, 8, 15, '2026-02-28 17:48:17', 1, 'LIQ009'),
(10, 'liquids', 45, 'data/images/products/liquids/elfliq_bbl.jpg', 0, NULL, 10, 15, '2026-02-28 17:48:17', 1, 'LIQ010'),
(11, 'liquids', 45, 'data/images/products/liquids/elfliq_bri.jpg', 0, NULL, 10, 15, '2026-02-28 17:48:17', 1, 'LIQ011'),
(12, 'liquids', 45, 'data/images/products/liquids/elfliq_srci.jpg', 0, NULL, 10, 15, '2026-02-28 17:48:17', 1, 'LIQ012'),
(13, 'liquids', 45, 'data/images/products/liquids/elfliq_clp.jpg', 0, NULL, 10, 15, '2026-02-28 17:48:17', 1, 'LIQ013'),
(14, 'liquids', 45, 'data/images/products/liquids/elfliq_sk.jpg', 0, NULL, 10, 15, '2026-02-28 17:48:17', 1, 'LIQ014'),
(15, 'liquids', 45, 'data/images/products/liquids/elfliq_ej.jpg', 0, NULL, 10, 15, '2026-02-28 17:48:17', 1, 'LIQ015'),
(16, 'liquids', 45, 'data/images/products/liquids/elfliq_pi.jpg', 0, NULL, 10, 15, '2026-02-28 17:48:17', 1, 'LIQ016'),
(17, 'liquids', 45, 'data/images/products/liquids/elfliq_ap.jpg', 0, NULL, 10, 15, '2026-02-28 17:48:17', 1, 'LIQ017'),
(18, 'liquids', 45, 'data/images/products/liquids/elfliq_wc.jpg', 0, NULL, 10, 15, '2026-02-28 17:48:17', 1, 'LIQ018'),
(19, 'liquids', 45, 'data/images/products/liquids/elfliq_swg.jpg', 0, NULL, 10, 15, '2026-02-28 17:48:17', 1, 'LIQ019'),
(20, 'liquids', 45, 'data/images/products/liquids/elfliq_g.jpg', 0, NULL, 10, 15, '2026-02-28 17:48:17', 1, 'LIQ020'),
(21, 'liquids', 45, 'data/images/products/liquids/elfliq_sb.jpg', 0, NULL, 10, 15, '2026-02-28 17:48:17', 1, 'LIQ021'),
(22, 'liquids', 45, 'data/images/products/liquids/elfliq_pl.jpg', 0, NULL, 10, 15, '2026-02-28 17:48:17', 1, 'LIQ022'),
(23, 'liquids', 45, 'data/images/products/liquids/elfliq_bsr.jpg', 0, NULL, 10, 15, '2026-02-28 17:48:17', 1, 'LIQ023'),
(24, 'liquids', 45, 'data/images/products/liquids/elfliq_jr.jpg', 0, NULL, 10, 15, '2026-02-28 17:48:17', 1, 'LIQ024'),
(25, 'liquids', 45, 'data/images/products/liquids/elfliq_ei.jpg', 0, NULL, 10, 15, '2026-02-28 17:48:17', 1, 'LIQ025'),
(26, 'disposables', 80, 'data/images/products/disposables/vozol_v40k_sk.jpg', 0, NULL, 6, 10, '2026-02-28 17:48:17', 1, 'DIS001'),
(27, 'disposables', 80, 'data/images/products/disposables/vozol_v40k_wbg.jpg', 0, NULL, 6, 10, '2026-02-28 17:48:17', 1, 'DIS002'),
(28, 'disposables', 80, 'data/images/products/disposables/vozol_v40k_pb.jpg', 0, NULL, 6, 10, '2026-02-28 17:48:17', 1, 'DIS003'),
(29, 'disposables', 80, 'data/images/products/disposables/elfbar_gh33pro_kpp.jpg', 0, NULL, 7, 10, '2026-02-28 17:48:17', 1, 'DIS004'),
(30, 'disposables', 80, 'data/images/products/disposables/elfbar_gh33pro_wi.jpg', 0, NULL, 7, 10, '2026-02-28 17:48:17', 1, 'DIS005'),
(31, 'disposables', 80, 'data/images/products/disposables/elfbar_gh33pro_aki.jpg', 0, NULL, 7, 10, '2026-02-28 17:48:17', 1, 'DIS006'),
(32, 'disposables', 80, 'data/images/products/disposables/elfbar_lkpro_sg.jpg', 0, NULL, 7, 10, '2026-02-28 17:48:17', 1, 'DIS007'),
(33, 'disposables', 80, 'data/images/products/disposables/elfbar_lkpro_wi.jpg', 0, NULL, 7, 10, '2026-02-28 17:48:17', 1, 'DIS008'),
(34, 'disposables', 80, 'data/images/products/disposables/elfbar_lkpro_cb.jpg', 0, NULL, 7, 10, '2026-02-28 17:48:17', 1, 'DIS009'),
(35, 'disposables', 80, 'data/images/products/disposables/elfbar_lkpro_pb.jpg', 0, NULL, 7, 10, '2026-02-28 17:48:17', 1, 'DIS010'),
(36, 'cartridges', 25, 'data/images/products/cartridges/cartridge_vaporesso_c20.jpg', 0, NULL, 5, 20, '2026-02-28 17:48:17', 1, 'CAR001'),
(37, 'cartridges', 25, 'data/images/products/cartridges/cartridge_vaporesso_c30.jpg', 0, NULL, 5, 20, '2026-02-28 17:48:17', 1, 'CAR002'),
(38, 'pods', 90, 'data/images/products/pods/pod_vaporesso_xros5_ow.jpg', 0, NULL, 4, 10, '2026-02-28 17:48:17', 1, 'POD001'),
(39, 'pods', 90, 'data/images/products/pods/pod_vaporesso_xros5_gs.jpg', 0, NULL, 4, 10, '2026-02-28 17:48:17', 1, 'POD002'),
(40, 'pods', 90, 'data/images/products/pods/pod_vaporesso_xros5_cb.jpg', 0, NULL, 4, 10, '2026-02-28 17:48:17', 1, 'POD003');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `products`
--
ALTER TABLE `products`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `sku` (`sku`) USING HASH,
  ADD KEY `idx_products_active_category_rank` (`active`,`category`(32),`rank`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `products`
--
ALTER TABLE `products`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=41;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
