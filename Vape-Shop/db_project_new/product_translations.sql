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
-- Table structure for table `product_translations`
--

CREATE TABLE `product_translations` (
  `id` bigint(20) NOT NULL,
  `product_id` bigint(20) NOT NULL,
  `language_code` varchar(2) NOT NULL,
  `name` varchar(255) NOT NULL,
  `description` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `product_translations`
--

INSERT INTO `product_translations` (`id`, `product_id`, `language_code`, `name`, `description`) VALUES
(1, 1, 'ru', 'Жидкость Vozol Salt Prime - Watermelon Bubble Gum', 'Сочный арбуз и сладкая жвачка 🍉🫧. Яркий фруктовый старт, плавная сладость и мягкое насыщенное послевкусие, которое не надоедает'),
(2, 1, 'ua', 'Рідина Vozol Salt Prime - Watermelon Bubble Gum', 'Соковитий кавун та солодка жувальна гумка 🍉🫧. Яскравий фруктовий старт, м\'яка солодкість і насичений післясмак без перевантаження'),
(3, 1, 'pl', 'Liquid Vozol Salt Prime - Watermelon Bubble Gum', 'Soczysty arbuz i słodka guma do żucia 🍉🫧. Intensywny owocowy start, gładka słodycz i pełny, przyjemny finisz'),
(4, 1, 'en', 'Vozol Salt Prime Watermelon Bubble Gum E-liquid', 'Juicy watermelon with sweet bubblegum 🍉🫧. Bright fruity hit, smooth sweetness and a rich finish that stays satisfying'),
(5, 2, 'ru', 'Жидкость Vozol Salt Prime - Mint Ice', 'Холодная мята ❄️🌿 с мощным освежающим эффектом. Чистый вкус, пробирающая прохлада и бодрящий финиш, который реально охлаждает'),
(6, 2, 'ua', 'Рідина Vozol Salt Prime - Mint Ice', 'Крижана м\'ята ❄️🌿 з потужною прохолодою. Чистий смак і сильний освіжаючий ефект, який відчувається з першої затяжки'),
(7, 2, 'pl', 'Liquid Vozol Salt Prime - Mint Ice', 'Lodowa mięta ❄️🌿 z mocnym efektem chłodzenia. Czysty smak i intensywne orzeźwienie od pierwszego zaciągnięcia'),
(8, 2, 'en', 'Vozol Salt Prime Mint Ice E-liquid', 'Icy mint freshness ❄️🌿 with powerful cooling. Clean taste and a strong refreshing hit from the first puff'),
(9, 3, 'ru', 'Жидкость Vozol Salt Prime - Mixed Berries', 'Насыщенный микс ягод 🍓🫐🍒. Глубокий вкус с идеальным балансом сладости и кислинки, сочный и яркий на каждом вдохе'),
(10, 3, 'ua', 'Рідина Vozol Salt Prime - Mixed Berries', 'Насичений мікс ягід 🍓🫐🍒. Глибокий смак з балансом солодкого та кислого, соковитий і яскравий'),
(11, 3, 'pl', 'Liquid Vozol Salt Prime - Mixed Berries', 'Bogaty mix jagód 🍓🫐🍒. Głęboki smak z idealnym balansem słodyczy i kwasowości, soczysty i wyrazisty'),
(12, 3, 'en', 'Vozol Salt Prime Mixed Berries E-liquid', 'Rich berry blend 🍓🫐🍒. Deep flavor with a perfect sweet-tangy balance, juicy and vibrant on every puff'),
(13, 4, 'ru', 'Жидкость Vozol Salt Prime - Blueberry Ice', 'Сладкая черника с холодным акцентом ❄️🫐. Ягодная глубина и освежающий удар создают долгое, мягкое и приятное послевкусие'),
(14, 4, 'ua', 'Рідина Vozol Salt Prime - Blueberry Ice', 'Солодка чорниця з холодним ефектом ❄️🫐. Ягідна насиченість і освіжаючий акцент для довгого м\'якого післясмаку'),
(15, 4, 'pl', 'Liquid Vozol Salt Prime - Blueberry Ice', 'Słodka borówka z chłodnym akcentem ❄️🫐. Intensywny jagodowy smak z odświeżającym finiszem i długim efektem'),
(16, 4, 'en', 'Vozol Salt Prime Blueberry Ice E-liquid', 'Sweet blueberry with an icy touch ❄️🫐. Rich berry depth with a refreshing kick and a long smooth finish'),
(17, 5, 'ru', 'Жидкость Vozol Salt Prime - Purple Candy', 'Насыщенная ягодная сладость 🍇⚡. Яркий конфетный профиль, плотный вкус и чистое удовольствие без лишней приторности'),
(18, 5, 'ua', 'Рідина Vozol Salt Prime - Purple Candy', 'Насичена ягідна солодкість 🍇⚡. Яскравий цукерковий профіль і чистий смак без зайвої солодкості'),
(19, 5, 'pl', 'Liquid Vozol Salt Prime - Purple Candy', 'Intensywna jagodowa słodycz 🍇⚡. Wyrazisty cukierkowy profil i czysty smak bez przesadnej słodyczy'),
(20, 5, 'en', 'Vozol Salt Prime Purple Candy E-liquid', 'Intense berry sweetness 🍇⚡. Bold candy profile with a clean taste and no overwhelming sweetness'),
(21, 6, 'ru', 'Жидкость Vozol Salt - Blue Razz Lemon', 'Голубая малина и кислый лимон 🍋🫐. Яркий цитрусовый удар, сочная кисло-сладкая связка и освежающий финиш, который держится долго'),
(22, 6, 'ua', 'Рідина Vozol Salt - Blue Razz Lemon', 'Блакитна малина та кислий лимон 🍋🫐. Яскравий цитрусовий акцент, соковитий баланс солодкого та кислого і освіжаючий довгий фініш'),
(23, 6, 'pl', 'Liquid Vozol Salt - Blue Razz Lemon', 'Niebieska malina i kwaśna cytryna 🍋🫐. Intensywny cytrusowy akcent, soczysty balans słodyczy i kwasowości oraz długi orzeźwiający finisz'),
(24, 6, 'en', 'Vozol Salt Blue Razz Lemon E-liquid', 'Blue raspberry with sour lemon 🍋🫐. Bright citrus hit, juicy sweet-tangy balance and a long refreshing finish'),
(25, 7, 'ru', 'Жидкость ELF LIQ - Pina Colada', 'Кокос и ананас 🥥🍹. Насыщенный тропический вкус, мягкая сладость и кремовая текстура с лёгким освежающим оттенком'),
(26, 7, 'ua', 'Рідина ELF LIQ - Pina Colada', 'Кокос та ананас 🥥🍹. Насичений тропічний смак, м\'яка солодкість і кремова текстура з легким освіжаючим акцентом'),
(27, 7, 'pl', 'Liquid ELF LIQ - Pina Colada', 'Kokos i ananas 🥥🍹. Intensywny tropikalny smak, gładka słodycz i kremowa struktura z lekkim orzeźwieniem'),
(28, 7, 'en', 'ELF LIQ Pina Colada E-liquid', 'Coconut and pineapple 🥥🍹. Rich tropical flavor, smooth sweetness and a creamy texture with a light refreshing touch'),
(29, 8, 'ru', 'Жидкость ELF LIQ - Strawberry Kiwi', 'Клубника и киви 🍓🥝. Сочный фруктовый микс, где сладость клубники идеально дополняется лёгкой кислинкой киви'),
(30, 8, 'ua', 'Рідина ELF LIQ - Strawberry Kiwi', 'Полуниця та ківі 🍓🥝. Соковитий фруктовий мікс, де солодкість полуниці поєднується з легкою кислинкою ківі'),
(31, 8, 'pl', 'Liquid ELF LIQ - Strawberry Kiwi', 'Truskawka i kiwi 🍓🥝. Soczysty owocowy mix, w którym słodycz truskawki łączy się z lekką kwasowością kiwi'),
(32, 8, 'en', 'ELF LIQ Strawberry Kiwi E-liquid', 'Strawberry and kiwi 🍓🥝. Juicy fruit blend where sweet strawberry meets a light tangy kiwi twist'),
(33, 9, 'ru', 'Жидкость ELF LIQ - Cherry Cola', 'Вишня и кола 🍒🥤. Насыщенный газированный вкус с яркой фруктовой нотой и сладким послевкусием'),
(34, 9, 'ua', 'Рідина ELF LIQ - Cherry Cola', 'Вишня та кола 🍒🥤. Насичений газований смак з яскравою фруктовою нотою та солодким післясмаком'),
(35, 9, 'pl', 'Liquid ELF LIQ - Cherry Cola', 'Wiśnia i cola 🍒🥤. Intensywny gazowany smak z wyraźną nutą owocową i słodkim finiszem'),
(36, 9, 'en', 'ELF LIQ Cherry Cola E-liquid', 'Cherry and cola 🍒🥤ю Rich fizzy flavor with a bold fruity note and a sweet aftertaste'),
(37, 10, 'ru', 'Жидкость ELF LIQ - Cola', 'Классический вкус колы 🥤. Глубокий сладкий профиль с газированной свежестью, максимально близкий к оригиналу'),
(38, 10, 'ua', 'Рідина ELF LIQ - Cola', 'Класичний смак коли 🥤. Глибокий солодкий профіль з газованою свіжістю, максимально наближений до оригіналу'),
(39, 10, 'pl', 'Liquid ELF LIQ - Cola', 'Klasyczny smak coli 🥤. Głęboki słodki profil z gazowaną świeżością, максимально zbliżony do oryginału'),
(40, 10, 'en', 'ELF LIQ Cola E-liquid', 'Classic cola flavor 🥤. Deep sweet profile with fizzy freshness, very close to the original'),
(41, 11, 'ru', 'Жидкость ELF LIQ - Cherry Lemon Peach', 'Вишня, лимон и персик 🍒🍋🍑. Сочный многослойный микс, где сладость фруктов раскрывается через лёгкую цитрусовую кислинку и даёт яркий освежающий финиш'),
(42, 11, 'ua', 'Рідина ELF LIQ - Cherry Lemon Peach', 'Вишня, лимон та персик 🍒🍋🍑. Соковитий багатошаровий мікс, де солодкість фруктів поєднується з легкою цитрусовою кислинкою та освіжаючим фінішем'),
(43, 11, 'pl', 'Liquid ELF LIQ - Cherry Lemon Peach', 'Wiśnia, cytryna i brzoskwinia 🍒🍋🍑. Soczysty, wielowarstwowy mix, w którym słodycz owoców łączy się z lekką cytrusową kwasowością i świeżym finiszem'),
(44, 11, 'en', 'ELF LIQ Cherry Lemon Peach E-liquid', 'Cherry, lemon and peach 🍒🍋🍑. Juicy layered blend where fruit sweetness meets a light citrus tang and a refreshing finish'),
(45, 12, 'ru', 'Жидкость ELF LIQ - Jasmine Raspberry', 'Жасмин и малина 🌸🍓. Лёгкий цветочно-ягодный профиль с мягкой сладостью и тонким ароматным послевкусием, раскрывается плавно и чисто'),
(46, 12, 'ua', 'Рідина ELF LIQ - Jasmine Raspberry', 'Жасмин та малина 🌸🍓. Легкий квітково-ягідний профіль з м\'якою солодкістю та витонченим ароматним післясмаком'),
(47, 12, 'pl', 'Liquid ELF LIQ - Jasmine Raspberry', 'Jaśmin i malina 🌸🍓. Delikatny kwiatowo-owocowy profil z łagodną słodyczą i subtelnym aromatycznym finiszem'),
(48, 12, 'en', 'ELF LIQ Jasmine Raspberry E-liquid', 'Jasmine and raspberry 🌸🍓. Light floral-fruity profile with soft sweetness and a subtle aromatic finish'),
(49, 13, 'ru', 'Жидкость ELF LIQ - Strawberry Banana', 'Клубника и банан 🍓🍌. Кремовый сладкий вкус с плотной текстурой и мягким фруктовым послевкусием, идеально на каждый день'),
(50, 13, 'ua', 'Рідина ELF LIQ - Strawberry Banana', 'Полуниця та банан 🍓🍌. Кремовий солодкий смак з насиченою текстурою та м\'яким фруктовим післясмаком'),
(51, 13, 'pl', 'Liquid ELF LIQ - Strawberry Banana', 'Truskawka i banan 🍓🍌. Kremowy, słodki smak z pełną strukturą i delikatnym owocowym finiszem'),
(52, 13, 'en', 'ELF LIQ Strawberry Banana E-liquid', 'Strawberry and banana 🍓🍌. Creamy sweet flavor with a rich texture and smooth fruity finish'),
(53, 14, 'ru', 'Жидкость ELF LIQ - Pink Lemonade Soda', 'Розовый лимонад 🍋🌸. Освежающий газированный вкус с ягодным оттенком и лёгкой кислинкой, яркий и бодрящий с первой затяжки'),
(54, 14, 'ua', 'Рідина ELF LIQ - Pink Lemonade Soda', 'Рожевий лимонад 🍋🌸. Освіжаючий газований смак з ягідним відтінком та легкою кислинкою, яскравий з першої затяжки'),
(55, 14, 'pl', 'Liquid ELF LIQ - Pink Lemonade Soda', 'Różowa lemoniada 🍋🌸. Orzeźwiający, gazowany smak z nutą jagód i lekką kwasowością, wyrazisty od pierwszego zaciągnięcia'),
(56, 14, 'en', 'ELF LIQ Pink Lemonade Soda E-liquid', 'Pink lemonade 🍋🌸. Refreshing fizzy taste with berry notes and a light tang, bright from the first puff'),
(57, 15, 'ru', 'Жидкость ELF LIQ - Grape Cherry', 'Виноград и вишня 🍇🍒. Глубокий насыщенный вкус с яркой ягодной сладостью и плотным послевкусием, которое долго держится'),
(58, 15, 'ua', 'Рідина ELF LIQ - Grape Cherry', 'Виноград та вишня 🍇🍒. Глибокий насичений смак з яскравою ягідною солодкістю та довгим післясмаком'),
(59, 15, 'pl', 'Liquid ELF LIQ - Grape Cherry', 'Winogrono i wiśnia 🍇🍒. Głęboki, intensywny smak z wyraźną jagodową słodyczą i długim finiszem'),
(60, 15, 'en', 'ELF LIQ Grape Cherry E-liquid', 'Grape and cherry 🍇🍒. Deep rich flavor with bold berry sweetness and a long-lasting finish'),
(61, 16, 'ru', 'Жидкость ELF LIQ - ElfBull Ice', 'Вкус энергетика с холодным эффектом ⚡❄️. Мощный сладко-кислый профиль с ярким ударом и освежающим холодом, который ощущается с первой затяжки'),
(62, 16, 'ua', 'Рідина ELF LIQ - ElfBull Ice', 'Смак енергетика з холодом ⚡❄️. Потужний солодко-кислий профіль з яскравим ефектом і освіжаючою прохолодою з першої затяжки'),
(63, 16, 'pl', 'Liquid ELF LIQ - ElfBull Ice', 'Smak napoju energetycznego z chłodem ⚡❄️. Intensywny słodko-kwaśny profil z mocnym uderzeniem i chłodzącym efektem od pierwszego zaciągnięcia'),
(64, 16, 'en', 'ELF LIQ ElfBull Ice E-liquid', 'Energy drink flavor with icy cooling ⚡❄️. Bold sweet-tangy profile with a strong hit and refreshing chill from the first puff'),
(65, 17, 'ru', 'Жидкость ELF LIQ - Peach Ice', 'Спелый персик 🍑 с холодным финишем ❄️. Сочный сладкий вкус с мягкой текстурой и освежающим холодом, идеально сбалансирован на каждый день'),
(66, 17, 'ua', 'Рідина ELF LIQ - Peach Ice', 'Стиглий персик 🍑 з холодним фінішем ❄️. Соковитий солодкий смак з м\'якою текстурою та освіжаючою прохолодою'),
(67, 17, 'pl', 'Liquid ELF LIQ - Peach Ice', 'Dojrzała brzoskwinia 🍑 z chłodnym finiszem ❄️. Soczysty słodki smak z gładką strukturą i odświeżającym chłodem'),
(68, 17, 'en', 'ELF LIQ Peach Ice E-liquid', 'Ripe peach 🍑 with an icy finish ❄️. Juicy sweetness with a smooth texture and refreshing coolness'),
(69, 18, 'ru', 'Картриджи Vaporesso XROS Corex 2.0 3ml 0,8 ohm', 'Современные картриджи с сетчатым испарителем 🔧⚙️. Улучшенная передача вкуса, стабильная подача жидкости и чистый пар, 3ml, 0.8 Ohm — идеально для комфортного MTL'),
(70, 18, 'ua', 'Картриджі Vaporesso XROS Corex 2.0 3ml 0,8 ohm', 'Сучасні картриджі з сітчастим випарником 🔧⚙️. Покращена передача смаку, стабільна подача рідини та чиста пара, 3ml, 0.8 Ohm — ідеально для MTL'),
(71, 18, 'pl', 'Wkłady Vaporesso XROS Corex 2.0 3ml 0,8 ohm', 'Nowoczesne wkłady z siatką 🔧⚙️. Lepsze oddanie smaku, stabilne podawanie liquidu i czysta para, 3ml, 0.8 Ohm — idealne do MTL'),
(72, 18, 'en', 'Vaporesso Cartridge XROS Corex 2.0 3ml 0.8 ohm', 'Advanced mesh cartridges 🔧⚙️. Enhanced flavor delivery, consistent wicking and clean vapor, 3ml, 0.8 Ohm — perfect for smooth MTL vaping'),
(73, 19, 'ru', 'Картриджи Vaporesso XROS Corex 2.0 3ml 0,6 ohm', 'Сменные картриджи с пониженным сопротивлением 🔧💨. Более плотный вкус, увеличенное количество пара и быстрый отклик при затяжке'),
(74, 19, 'ua', 'Картриджі Vaporesso XROS Corex 2.0 3ml 0,6 ohm', 'Змінні картриджі з пониженим опором 🔧💨. Більш насичений смак, більше пари та швидка реакція при затяжці'),
(75, 19, 'pl', 'Wkłady Vaporesso XROS Corex 2.0 3ml 0,6 ohm', 'Wkłady o niższej rezystancji 🔧💨. Intensywniejszy smak, więcej pary i szybka reakcja przy zaciągnięciu'),
(76, 19, 'en', 'Vaporesso Cartridge XROS Corex 2.0 3ml 0.6 ohm', 'Lower resistance cartridges 🔧💨. Richer flavor, increased vapor production and fast draw response'),
(77, 20, 'ru', 'Жидкость ELF LIQ - Sour Watermelon Gummy', 'Кислый арбузный мармелад 🍉🍬, яркий сладко-кислый вкус с сочной подачей и освежающим финишем'),
(78, 20, 'ua', 'Рідина ELF LIQ - Sour Watermelon Gummy', 'Кислий кавуновий мармелад 🍉🍬, яскравий солодко-кислий смак із соковитим ефектом та освіжаючим фінішем'),
(79, 20, 'pl', 'Liquid ELF LIQ - Sour Watermelon Gummy', 'Kwaśny arbuzowy żelek 🍉🍬, intensywny słodko-kwaśny smak z soczystym efektem i orzeźwiającym finiszem'),
(80, 20, 'en', 'ELF LIQ Sour Watermelon Gummy E-liquid', 'Sour watermelon gummy 🍉🍬, bold sweet-tangy flavor with a juicy feel and refreshing finish'),
(81, 21, 'ru', 'Жидкость ELF LIQ - Watermelon Cherry', 'Арбуз и вишня 🍉🍒, сочный фруктовый дуэт с насыщенной сладостью и лёгкой кислинкой'),
(82, 21, 'ua', 'Рідина ELF LIQ - Watermelon Cherry', 'Кавун і вишня 🍉🍒, соковитий фруктовий дует із насиченою солодкістю та легкою кислинкою'),
(83, 21, 'pl', 'Liquid ELF LIQ - Watermelon Cherry', 'Arbuz i wiśnia 🍉🍒, soczysty owocowy duet z wyraźną słodyczą i lekką kwasowością'),
(84, 21, 'en', 'ELF LIQ Watermelon Cherry E-liquid', 'Watermelon and cherry 🍉🍒, juicy fruit duo with rich sweetness and a light tang'),
(85, 22, 'ru', 'Жидкость ELF LIQ - Blueberry Sour Raspberry', 'Черника и кислая малина 🫐🍓, мощный ягодный вкус с яркой кислинкой и освежающим эффектом'),
(86, 22, 'ua', 'Рідина ELF LIQ - Blueberry Sour Raspberry', 'Чорниця та кисла малина 🫐🍓, насичений ягідний смак із яскравою кислинкою та освіжаючим ефектом'),
(87, 22, 'pl', 'Liquid ELF LIQ - Blueberry Sour Raspberry', 'Borówka i kwaśna malina 🫐🍓, intensywny smak jagodowy z wyraźną kwasowością i orzeźwiającym efektem'),
(88, 22, 'en', 'ELF LIQ Blueberry Sour Raspberry E-liquid', 'Blueberry and sour raspberry 🫐🍓, bold berry flavor with a sharp tang and refreshing effect'),
(89, 23, 'ru', 'Жидкость ELF LIQ - Apple Peach', 'Яблоко и персик 🍏🍑, свежий фруктовый баланс с мягкой сладостью и сочным послевкусием'),
(90, 23, 'ua', 'Рідина ELF LIQ - Apple Peach', 'Яблуко та персик 🍏🍑, свіжий фруктовий баланс із м\'якою солодкістю та соковитим післясмаком'),
(91, 23, 'pl', 'Liquid ELF LIQ - Apple Peach', 'Jabłko i brzoskwinia 🍏🍑, świeży owocowy balans z delikatną słodyczą i soczystym finiszem'),
(92, 23, 'en', 'ELF LIQ Apple Peach E-liquid', 'Apple and peach 🍏🍑, fresh fruity balance with soft sweetness and a juicy finish'),
(93, 24, 'ru', 'Жидкость HQD Salt - Mr Blue', 'Микс лесных ягод 🫐🍇, глубокий насыщенный вкус с лёгкой прохладой и ярким финишем'),
(94, 24, 'ua', 'Рідина HQD Salt - Mr Blue', 'Мікс лісових ягід 🫐🍇, глибокий насичений смак із легкою прохолодою та яскравим фінішем'),
(95, 24, 'pl', 'Liquid HQD Salt - Mr Blue', 'Mix leśnych jagód 🫐🍇, głęboki intensywny smak z lekkim chłodem i wyrazistym finiszem'),
(96, 24, 'en', 'HQD Salt Mr Blue E-liquid', 'Mixed forest berries 🫐🍇, deep rich flavor with a light cool touch and a bold finish'),
(97, 25, 'ru', 'Жидкость HQD Salt - Black Dragon', 'Темные ягоды и экзотика 🐉🍇, насыщенный вкус с плотной сладостью и глубоким послевкусием'),
(98, 25, 'ua', 'Рідина HQD Salt - Black Dragon', 'Темні ягоди та екзотика 🐉🍇, насичений смак із щільною солодкістю та глибоким післясмаком'),
(99, 25, 'pl', 'Liquid HQD Salt - Black Dragon', 'Ciemne jagody i egzotyka 🐉🍇, intensywny smak z wyraźną słodyczą i głębokim finiszem'),
(100, 25, 'en', 'HQD Salt Black Dragon E-liquid', 'Dark berries with exotic notes 🐉🍇, rich flavor with bold sweetness and a deep finish'),
(101, 26, 'ru', 'Vozol Vista 40000 - Watermelon Bubble Gum', 'Арбуз и жвачка 🍉🫧, сочная сладость с мягким раскрытием, густым вкусом и долгим чистым финишем'),
(102, 26, 'ua', 'Vozol Vista 40000 - Watermelon Bubble Gum', 'Кавун і жувальна гумка 🍉🫧, соковита солодкість із м\'яким розкриттям та тривалим чистим фінішем'),
(103, 26, 'pl', 'Vozol Vista 40000 - Watermelon Bubble Gum', 'Arbuz i guma do żucia 🍉🫧, soczysta słodycz z gładkim rozwinięciem i długim czystym finiszem'),
(104, 26, 'en', 'Vozol Vista 40000 Watermelon Bubble Gum', 'Watermelon and bubblegum 🍉🫧, juicy sweetness with a smooth buildup and a long clean finish'),
(105, 27, 'ru', 'Vozol Vista 40000 - Frozen Strawberry Kiwi', 'Клубника и киви с холодом 🍓🥝❄️, сочный баланс сладости и кислинки с мощным освежающим эффектом'),
(106, 27, 'ua', 'Vozol Vista 40000 - Frozen Strawberry Kiwi', 'Полуниця та ківі з холодом 🍓🥝❄️, соковитий баланс солодкого й кислого з освіжаючим ефектом'),
(107, 27, 'pl', 'Vozol Vista 40000 - Frozen Strawberry Kiwi', 'Truskawka i kiwi z chłodem 🍓🥝❄️, soczysty balans słodyczy i kwasowości z orzeźwiającym efektem'),
(108, 27, 'en', 'Vozol Vista 40000 Frozen Strawberry Kiwi', 'Strawberry and kiwi with ice 🍓🥝❄️, juicy sweet-tangy balance with a strong cooling hit'),
(109, 28, 'ru', 'Vozol Vista 40000 - Peach Berry', 'Персик и ягоды 🍑🍓, мягкий сладкий микс с насыщенной фруктовой глубиной и приятным послевкусием'),
(110, 28, 'ua', 'Vozol Vista 40000 - Peach Berry', 'Персик і ягоди 🍑🍓, м\'який солодкий мікс із насиченим фруктовим профілем та післясмаком'),
(111, 28, 'pl', 'Vozol Vista 40000 - Peach Berry', 'Brzoskwinia i jagody 🍑🍓, gładki słodki mix o głębokim owocowym smaku'),
(112, 28, 'en', 'Vozol Vista 40000 Peach Berry', 'Peach and berries 🍑🍓, smooth sweet blend with rich fruity depth and a soft aftertaste'),
(113, 29, 'ru', 'ELF BAR GH33000 Pro - Kiwi Pineapple Peach', 'Киви, ананас и персик 🥝🍍🍑, тропический взрыв с сочной сладостью и ярким освежающим послевкусием'),
(114, 29, 'ua', 'ELF BAR GH33000 Pro - Kiwi Pineapple Peach', 'Ківі, ананас і персик 🥝🍍🍑, тропічний вибух із соковитою солодкістю та свіжим післясмаком'),
(115, 29, 'pl', 'ELF BAR GH33000 Pro - Kiwi Pineapple Peach', 'Kiwi, ananas i brzoskwinia 🥝🍍🍑, tropikalny wybuch z soczystą słodyczą i świeżym finiszem'),
(116, 29, 'en', 'ELF BAR GH33000 Pro Kiwi Pineapple Peach', 'Kiwi, pineapple and peach 🥝🍍🍑, tropical burst with juicy sweetness and a fresh finish'),
(117, 30, 'ru', 'ELF BAR GH33000 Pro - Apple Kiwi Ice', 'Яблоко и киви с холодом 🍏🥝❄️, свежий фруктовый баланс с яркой прохладой и чистым финишем'),
(118, 30, 'ua', 'ELF BAR GH33000 Pro - Apple Kiwi Ice', 'Яблуко та ківі з холодом 🍏🥝❄️, свіжий фруктовий баланс із яскравою прохолодою та чистим фінішем'),
(119, 30, 'pl', 'ELF BAR GH33000 Pro - Apple Kiwi Ice', 'Jabłko i kiwi z chłodem 🍏🥝❄️, świeży balans owoców z wyraźnym chłodem i czystym finiszem'),
(120, 30, 'en', 'ELF BAR GH33000 Pro Apple Kiwi Ice', 'Apple and kiwi with ice 🍏🥝❄️, fresh fruity balance with a crisp cooling finish'),
(121, 31, 'ru', 'ELF BAR Lush King Pro - Pomegranate Burst', 'Гранатовый взрыв 🍎💥, насыщенный сладко-кислый вкус с плотным телом и мощным финишем'),
(122, 31, 'ua', 'ELF BAR Lush King Pro - Pomegranate Burst', 'Гранатовий вибух 🍎💥, насичений солодко-кислий смак із щільною текстурою та яскравим фінішем'),
(123, 31, 'pl', 'ELF BAR Lush King Pro - Pomegranate Burst', 'Granatowy wybuch 🍎💥, intensywny słodko-kwaśny smak o pełnej strukturze i mocnym finiszu'),
(124, 31, 'en', 'ELF BAR Lush King Pro Pomegranate Burst', 'Pomegranate burst 🍎💥, rich sweet-tangy flavor with a dense body and a powerful finish'),
(125, 32, 'ru', 'ELF BAR Lush King Pro - Starfruit Grape', 'Карамбола и виноград ⭐🍇, экзотический сладкий микс с мягким раскрытием и лёгкой свежестью'),
(126, 32, 'ua', 'ELF BAR Lush King Pro - Starfruit Grape', 'Карамбола та виноград ⭐🍇, екзотичний солодкий мікс із м\'яким розкриттям та свіжістю'),
(127, 32, 'pl', 'ELF BAR Lush King Pro - Starfruit Grape', 'Karambola i winogrono ⭐🍇, egzotyczny słodki mix z gładkim rozwinięciem i nutą świeżości'),
(128, 32, 'en', 'ELF BAR Lush King Pro Starfruit Grape', 'Starfruit and grape ⭐🍇, exotic sweet blend with a smooth buildup and a hint of freshness'),
(129, 33, 'ru', 'ELF BAR Lush King Pro - Watermelon Ice', 'Арбуз с холодом 🍉❄️, сочный сладкий вкус с мощным ледяным эффектом и чистым освежающим финишем'),
(130, 33, 'ua', 'ELF BAR Lush King Pro - Watermelon Ice', 'Кавун із холодом 🍉❄️, соковитий солодкий смак із сильним крижаним ефектом та чистим фінішем'),
(131, 33, 'pl', 'ELF BAR Lush King Pro - Watermelon Ice', 'Arbuz z chłodem 🍉❄️, soczysty słodki smak z mocnym efektem lodowym i czystym finiszem'),
(132, 33, 'en', 'ELF BAR Lush King Pro Watermelon Ice', 'Watermelon with ice 🍉❄️, juicy sweet flavor with a strong cooling effect and a clean finish');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `product_translations`
--
ALTER TABLE `product_translations`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_product_lang` (`product_id`,`language_code`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `product_translations`
--
ALTER TABLE `product_translations`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=133;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `product_translations`
--
ALTER TABLE `product_translations`
  ADD CONSTRAINT `product_translations_ibfk_1` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
