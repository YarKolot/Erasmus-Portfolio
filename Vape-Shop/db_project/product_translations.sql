-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Nov 29, 2026 at 11:28 AM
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
-- Table structure for table `product_translations`
--

CREATE TABLE `product_translations` (
  `id` int(11) NOT NULL,
  `product_id` int(11) NOT NULL,
  `language_code` varchar(2) NOT NULL,
  `name` text NOT NULL,
  `description` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `product_translations`
--

INSERT INTO `product_translations` (`id`, `product_id`, `language_code`, `name`, `description`) VALUES
(1, 1, 'ru', 'Жидкость Vozol Salt Prime Purple Candy', 'Vozol Salt Prime Purple Candy – яркий пурпурный вкус, сладко и чисто, без лишнего пафоса 🍇⚡'),
(2, 1, 'ua', 'Рідина Vozol Salt Prime Purple Candy', 'Vozol Salt Prime Purple Candy – яскравий пурпурний смак, солодко й чисто, без зайвого пафосу 🍇⚡'),
(3, 1, 'pl', 'Liquid Vozol Salt Prime Purple Candy', 'Vozol Salt Prime Purple Candy – intensywny purpurowy smak, słodko i czysto, bez zbędnego patosu 🍇⚡'),
(4, 1, 'en', 'Vozol Salt Prime Purple Candy E-liquid', 'Vozol Salt Prime Purple Candy – bold purple sweetness, smooth and clean with no extra hype 🍇⚡'),
(5, 2, 'ru', 'Жидкость Vozol Salt Prime Peach Berry', 'Vozol Salt Prime Peach Berry – сочный микс персика и ягод 🍑🍓, мягко тает и дарит чистый, свежий вайб'),
(6, 2, 'ua', 'Рідина Vozol Salt Prime Peach Berry', 'Vozol Salt Prime Peach Berry – соковитий мікс персика та ягід 🍑🍓, м’яко розкривається й дарує свіжий вайб'),
(7, 2, 'pl', 'Liquid Vozol Salt Prime Peach Berry', 'Vozol Salt Prime Peach Berry – soczysta mieszanka brzoskwini i jagód 🍑🍓, gładko i świeżo'),
(8, 2, 'en', 'Vozol Salt Prime Peach Berry E-liquid', 'Vozol Salt Prime Peach Berry – juicy peach and berries blend 🍑🍓, smooth and refreshingly clean'),
(9, 3, 'ru', 'Жидкость Vozol Salt Prime Sour Apple Ice', 'Vozol Salt Prime Sour Apple Ice – кислый яблочный взрыв с ледяной свежестью 🍏❄️, бодрит и оставляет чистый, острый вайб'),
(10, 3, 'ua', 'Рідина Vozol Salt Prime Sour Apple Ice', 'Vozol Salt Prime Sour Apple Ice – кислий яблучний вибух із крижаною свіжістю 🍏❄️, бадьорить і залишає чистий, гострий вайб'),
(11, 3, 'pl', 'Liquid Vozol Salt Prime Sour Apple Ice', 'Vozol Salt Prime Sour Apple Ice – kwaśne jabłko z lodowym finiszem 🍏❄️, orzeźwia i pozostawia czysty, wyraźny smak'),
(12, 3, 'en', 'Vozol Salt Prime Sour Apple Ice E-liquid', 'Vozol Salt Prime Sour Apple Ice – sharp sour apple with icy finish 🍏❄️, energizing with a crisp, clean vibe'),
(13, 4, 'ru', 'Жидкость Vozol Salt Prime Mixed Berries', 'Vozol Salt Prime Mixed Berries – ягодный микс 🍓🫐, сладко-кислый, свежий и насыщенный'),
(14, 4, 'ua', 'Рідина Vozol Salt Prime Mixed Berries', 'Vozol Salt Prime Mixed Berries – ягідний мікс 🍓🫐, солодко-кислий, свіжий та насичений'),
(15, 4, 'pl', 'Liquid Vozol Salt Prime Mixed Berries', 'Vozol Salt Prime Mixed Berries – mix jagód 🍓🫐, słodko-kwaśny, świeży i bogaty'),
(16, 4, 'en', 'Vozol Salt Prime Mixed Berries E-liquid', 'Vozol Salt Prime Mixed Berries – rich berry mix 🍓🫐, sweet and tangy, fresh and full'),
(17, 5, 'ru', 'Жидкость Vozol Salt Prime Watermelon Bubblegum', 'Vozol Salt Prime Watermelon Bubblegum – сочный арбуз с жевательной сладостью 🍉, мягкий и насыщенный'),
(18, 5, 'ua', 'Рідина Vozol Salt Prime Watermelon Bubblegum', 'Vozol Salt Prime Watermelon Bubblegum – соковитий кавун із жувальною солодкістю 🍉, м’який та насичений'),
(19, 5, 'pl', 'Liquid Vozol Salt Prime Watermelon Bubblegum', 'Vozol Salt Prime Watermelon Bubblegum – soczysty arbuz z nutą gumy balonowej 🍉, miękki i pełny'),
(20, 5, 'en', 'Vozol Salt Prime Watermelon Bubblegum E-liquid', 'Vozol Salt Prime Watermelon Bubblegum – juicy watermelon with bubblegum sweetness 🍉, soft and rich'),
(21, 6, 'ru', 'Жидкость Vozol Salt Lavafire', 'Vozol Salt Lavafire – насыщенный вкус с огненным характером 🔥, плотный и тёплый'),
(22, 6, 'ua', 'Рідина Vozol Salt Lavafire', 'Vozol Salt Lavafire – насичений смак із вогняним характером 🔥, щільний та теплий'),
(23, 6, 'pl', 'Liquid Vozol Salt Lavafire', 'Vozol Salt Lavafire – intensywny smak o ognistym charakterze 🔥, gęsty i ciepły'),
(24, 6, 'en', 'Vozol Salt Lavafire E-liquid', 'Vozol Salt Lavafire – bold fiery flavor 🔥, dense and warm'),
(25, 7, 'ru', 'Жидкость Vozol Salt Blueberry Ice', 'Vozol Salt Blueberry Ice – сочная черника с холодным финишем 🫐❄️, сладко и свежо'),
(26, 7, 'ua', 'Рідина Vozol Salt Blueberry Ice', 'Vozol Salt Blueberry Ice – соковита чорниця з крижаним фінішем 🫐❄️, солодко та свіжо'),
(27, 7, 'pl', 'Liquid Vozol Salt Blueberry Ice', 'Vozol Salt Blueberry Ice – soczysta borówka z lodowym finiszem 🫐❄️, słodko i świeżo'),
(28, 7, 'en', 'Vozol Salt Blueberry Ice E-liquid', 'Vozol Salt Blueberry Ice – juicy blueberry with icy finish 🫐❄️, sweet and fresh'),
(29, 8, 'ru', 'Жидкость HQD Mr Blue', 'HQD Mr Blue – тёмный ягодный микс 🫐🍇 с лёгкой прохладой, насыщенно и глубоко'),
(30, 8, 'ua', 'Рідина HQD Mr Blue', 'HQD Mr Blue – темний ягідний мікс 🫐🍇 з легкою прохолодою, насичено і глибоко'),
(31, 8, 'pl', 'Liquid HQD Mr Blue', 'HQD Mr Blue – ciemny mix jagód 🫐🍇 z delikatnym chłodem, bogato i głęboko'),
(32, 8, 'en', 'HQD Mr Blue E-liquid', 'HQD Mr Blue – dark berry blend 🫐🍇 with a cool touch, rich and deep'),
(33, 9, 'ru', 'Жидкость HQD Black Dragon', 'HQD Black Dragon – мощный фруктовый драйв 🐉🔥, сладко и дерзко'),
(34, 9, 'ua', 'Рідина HQD Black Dragon', 'HQD Black Dragon – потужний фруктовий драйв 🐉🔥, солодко і сміливо'),
(35, 9, 'pl', 'Liquid HQD Black Dragon', 'HQD Black Dragon – mocny owocowy klimat 🐉🔥, słodko i odważnie'),
(36, 9, 'en', 'HQD Black Dragon E-liquid', 'HQD Black Dragon – bold fruity energy 🐉🔥, sweet and daring'),
(37, 10, 'ru', 'Жидкость ELFLIQ BlackBerry Lemon', 'ELFLIQ BlackBerry Lemon – ежевика и лимон 🍋, сладко-кислый баланс и яркий вкус'),
(38, 10, 'ua', 'Рідина ELFLIQ BlackBerry Lemon', 'ELFLIQ BlackBerry Lemon – ожина та лимон 🍋, солодко-кислий баланс і яскравий смак'),
(39, 10, 'pl', 'Liquid ELFLIQ BlackBerry Lemon', 'ELFLIQ BlackBerry Lemon – jeżyna i cytryna 🍋, słodko-kwaśny balans i intensywny smak'),
(40, 10, 'en', 'ELFLIQ BlackBerry Lemon E-liquid', 'ELFLIQ BlackBerry Lemon – blackberry meets lemon 🍋, sweet and tangy with bright flavor'),
(41, 11, 'ru', 'Жидкость ELFLIQ Blue Razz Ice', 'ELFLIQ Blue Razz Ice – голубая малина с ледяным ударом 🫐❄️, ярко и свежо'),
(42, 11, 'ua', 'Рідина ELFLIQ Blue Razz Ice', 'ELFLIQ Blue Razz Ice – блакитна малина з холодом 🫐❄️, яскраво та свіжо'),
(43, 11, 'pl', 'Liquid ELFLIQ Blue Razz Ice', 'ELFLIQ Blue Razz Ice – niebieska malina z lodowym efektem 🫐❄️, jasno i świeżo'),
(44, 11, 'en', 'ELFLIQ Blue Razz Ice E-liquid', 'ELFLIQ Blue Razz Ice – blue raspberry with icy kick 🫐❄️, bright and fresh'),
(45, 12, 'ru', 'Жидкость ELFLIQ Strawberry Raspberry Cherry Ice', 'ELFLIQ Strawberry Raspberry Cherry Ice – тройной ягодный микс 🍓🍒❄️ с холодным финишем'),
(46, 12, 'ua', 'Рідина ELFLIQ Strawberry Raspberry Cherry Ice', 'ELFLIQ Strawberry Raspberry Cherry Ice – потрійний ягідний мікс 🍓🍒❄️ з холодним фінішем'),
(47, 12, 'pl', 'Liquid ELFLIQ Strawberry Raspberry Cherry Ice', 'ELFLIQ Strawberry Raspberry Cherry Ice – potrójny mix jagód 🍓🍒❄️ z lodowym finiszem'),
(48, 12, 'en', 'ELFLIQ Strawberry Raspberry Cherry Ice E-liquid', 'ELFLIQ Strawberry Raspberry Cherry Ice – triple berry blast 🍓🍒❄️ with icy finish'),
(49, 13, 'ru', 'Жидкость ELFLIQ Cherry Lemon Peach', 'ELFLIQ Cherry Lemon Peach – вишня, лимон и персик 🍒🍋🍑, сочный фруктовый баланс с лёгкой кислинкой'),
(50, 13, 'ua', 'Рідина ELFLIQ Cherry Lemon Peach', 'ELFLIQ Cherry Lemon Peach – вишня, лимон та персик 🍒🍋🍑, соковитий фруктовий баланс з легкою кислинкою'),
(51, 13, 'pl', 'Liquid ELFLIQ Cherry Lemon Peach', 'ELFLIQ Cherry Lemon Peach – wiśnia, cytryna i brzoskwinia 🍒🍋🍑, soczysty owocowy balans'),
(52, 13, 'en', 'ELFLIQ Cherry Lemon Peach E-liquid', 'ELFLIQ Cherry Lemon Peach – cherry, lemon and peach 🍒🍋🍑, juicy fruity balance with a light tang'),
(53, 14, 'ru', 'Жидкость ELFLIQ Strawberry Kiwi', 'ELFLIQ Strawberry Kiwi – клубника и киви 🍓🥝, сладко и тропически свежо'),
(54, 14, 'ua', 'Рідина ELFLIQ Strawberry Kiwi', 'ELFLIQ Strawberry Kiwi – полуниця та ківі 🍓🥝, солодко й тропічно свіжо'),
(55, 14, 'pl', 'Liquid ELFLIQ Strawberry Kiwi', 'ELFLIQ Strawberry Kiwi – truskawka i kiwi 🍓🥝, słodko i tropikalnie świeżo'),
(56, 14, 'en', 'ELFLIQ Strawberry Kiwi E-liquid', 'ELFLIQ Strawberry Kiwi – strawberry and kiwi 🍓🥝, sweet with tropical freshness'),
(57, 15, 'ru', 'Жидкость ELFLIQ Elf Jack', 'ELFLIQ Elf Jack – сочное зелёное яблоко 🍏, чистый и освежающий вкус без лишней сладости'),
(58, 15, 'ua', 'Рідина ELFLIQ Elf Jack', 'ELFLIQ Elf Jack – соковите зелене яблуко 🍏, чистий та освіжаючий смак без зайвої солодкості'),
(59, 15, 'pl', 'Liquid ELFLIQ Elf Jack', 'ELFLIQ Elf Jack – soczyste zielone jabłko 🍏, świeży i czysty smak bez nadmiernej słodyczy'),
(60, 15, 'en', 'ELFLIQ Elf Jack E-liquid', 'ELFLIQ Elf Jack – crisp green apple 🍏, clean and refreshing without extra sweetness'),
(61, 16, 'ru', 'Жидкость ELFLIQ Peach Ice', 'ELFLIQ Peach Ice – спелый персик с ледяным финишем 🍑❄️, мягко и освежающе'),
(62, 16, 'ua', 'Рідина ELFLIQ Peach Ice', 'ELFLIQ Peach Ice – стиглий персик із крижаним фінішем 🍑❄️, м’яко та освіжаюче'),
(63, 16, 'pl', 'Liquid ELFLIQ Peach Ice', 'ELFLIQ Peach Ice – dojrzała brzoskwinia z lodowym finiszem 🍑❄️, łagodnie i orzeźwiająco'),
(64, 16, 'en', 'ELFLIQ Peach Ice E-liquid', 'ELFLIQ Peach Ice – ripe peach with icy finish 🍑❄️, smooth and refreshing'),
(65, 17, 'ru', 'Жидкость ELFLIQ Apple Peach', 'ELFLIQ Apple Peach – яблоко и персик 🍏🍑, лёгкий сладкий дуэт с мягким послевкусием'),
(66, 17, 'ua', 'Рідина ELFLIQ Apple Peach', 'ELFLIQ Apple Peach – яблуко та персик 🍏🍑, легкий солодкий дует з м’яким післясмаком'),
(67, 17, 'pl', 'Liquid ELFLIQ Apple Peach', 'ELFLIQ Apple Peach – jabłko i brzoskwinia 🍏🍑, lekki słodki duet z delikatnym posmakiem'),
(68, 17, 'en', 'ELFLIQ Apple Peach E-liquid', 'ELFLIQ Apple Peach – apple and peach 🍏🍑, smooth sweet duo with gentle aftertaste'),
(69, 18, 'ru', 'Жидкость ELFLIQ Watermelon Cherry', 'ELFLIQ Watermelon Cherry – арбуз и вишня 🍉🍒, сочный микс с ярким характером'),
(70, 18, 'ua', 'Рідина ELFLIQ Watermelon Cherry', 'ELFLIQ Watermelon Cherry – кавун та вишня 🍉🍒, соковитий мікс з яскравим характером'),
(71, 18, 'pl', 'Liquid ELFLIQ Watermelon Cherry', 'ELFLIQ Watermelon Cherry – arbuz i wiśnia 🍉🍒, soczyste połączenie z wyraźnym charakterem'),
(72, 18, 'en', 'ELFLIQ Watermelon Cherry E-liquid', 'ELFLIQ Watermelon Cherry – watermelon and cherry 🍉🍒, juicy bold mix'),
(73, 19, 'ru', 'Жидкость ELFLIQ Sour Watermelon Gummy', 'ELFLIQ Sour Watermelon Gummy – кислый арбузный мармелад 🍉🍬, ярко и с характерной кислинкой'),
(74, 19, 'ua', 'Рідина ELFLIQ Sour Watermelon Gummy', 'ELFLIQ Sour Watermelon Gummy – кислий кавуновий мармелад 🍉🍬, яскраво та з характерною кислинкою'),
(75, 19, 'pl', 'Liquid ELFLIQ Sour Watermelon Gummy', 'ELFLIQ Sour Watermelon Gummy – kwaśny arbuzowy żelek 🍉🍬, jasno i z wyraźną kwasowością'),
(76, 19, 'en', 'ELFLIQ Sour Watermelon Gummy E-liquid', 'ELFLIQ Sour Watermelon Gummy – sour watermelon candy 🍉🍬 with a tangy kick'),
(77, 20, 'ru', 'Жидкость ELFLIQ Grape', 'ELFLIQ Grape – насыщенный виноград 🍇, сладко и глубоко без перегруза'),
(78, 20, 'ua', 'Рідина ELFLIQ Grape', 'ELFLIQ Grape – насичений виноград 🍇, солодко та глибоко без перевантаження'),
(79, 20, 'pl', 'Liquid ELFLIQ Grape', 'ELFLIQ Grape – intensywne winogrono 🍇, słodko i wyraziście, bez przeciążenia'),
(80, 20, 'en', 'ELFLIQ Grape E-liquid', 'ELFLIQ Grape – rich grape flavor 🍇, sweet and full without overload'),
(81, 21, 'ru', 'Жидкость ELFLIQ Strawberry Banana', 'ELFLIQ Strawberry Banana – клубника и банан 🍓🍌, мягкий сливочный фруктовый микс'),
(82, 21, 'ua', 'Рідина ELFLIQ Strawberry Banana', 'ELFLIQ Strawberry Banana – полуниця та банан 🍓🍌, м’який фруктовий мікс'),
(83, 21, 'pl', 'Liquid ELFLIQ Strawberry Banana', 'ELFLIQ Strawberry Banana – truskawka i banan 🍓🍌, gładkie owocowe połączenie'),
(84, 21, 'en', 'ELFLIQ Strawberry Banana E-liquid', 'ELFLIQ Strawberry Banana – strawberry and banana 🍓🍌, smooth fruity blend'),
(85, 22, 'ru', 'Жидкость ELFLIQ Pink Lemonade', 'ELFLIQ Pink Lemonade – розовый лимонад 🍋🌸, освежающий цитрусовый драйв'),
(86, 22, 'ua', 'Рідина ELFLIQ Pink Lemonade', 'ELFLIQ Pink Lemonade – рожевий лимонад 🍋🌸, освіжаючий цитрусовий вайб'),
(87, 22, 'pl', 'Liquid ELFLIQ Pink Lemonade', 'ELFLIQ Pink Lemonade – różowa lemoniada 🍋🌸, orzeźwiający cytrusowy klimat'),
(88, 22, 'en', 'ELFLIQ Pink Lemonade E-liquid', 'ELFLIQ Pink Lemonade – pink lemonade 🍋🌸, refreshing citrus vibe'),
(89, 23, 'ru', 'Жидкость ELFLIQ Blueberry Sour Raspberry', 'ELFLIQ Blueberry Sour Raspberry – черника и кислая малина 🫐🍓, яркий контраст сладости и кислинки'),
(90, 23, 'ua', 'Рідина ELFLIQ Blueberry Sour Raspberry', 'ELFLIQ Blueberry Sour Raspberry – чорниця та кисла малина 🫐🍓, яскравий контраст солодкості та кислинки'),
(91, 23, 'pl', 'Liquid ELFLIQ Blueberry Sour Raspberry', 'ELFLIQ Blueberry Sour Raspberry – borówka i kwaśna malina 🫐🍓, wyraźny kontrast słodyczy i kwasowości'),
(92, 23, 'en', 'ELFLIQ Blueberry Sour Raspberry E-liquid', 'ELFLIQ Blueberry Sour Raspberry – blueberry and sour raspberry 🫐🍓, bright sweet and sour contrast'),
(93, 24, 'ru', 'Жидкость ELFLIQ Jasmine Raspberry', 'ELFLIQ Jasmine Raspberry – нежный жасмин и малина 🌸🍓, тонкий ароматный баланс'),
(94, 24, 'ua', 'Рідина ELFLIQ Jasmine Raspberry', 'ELFLIQ Jasmine Raspberry – ніжний жасмин і малина 🌸🍓, тонкий ароматний баланс'),
(95, 24, 'pl', 'Liquid ELFLIQ Jasmine Raspberry', 'ELFLIQ Jasmine Raspberry – delikatny jaśmin i malina 🌸🍓, subtelna aromatyczna równowaga'),
(96, 24, 'en', 'ELFLIQ Jasmine Raspberry E-liquid', 'ELFLIQ Jasmine Raspberry – soft jasmine with raspberry 🌸🍓, subtle aromatic balance'),
(97, 25, 'ru', 'Жидкость ELFLIQ Elfbull Ice', 'ELFLIQ Elfbull Ice – энергетический вкус с ледяным ударом ⚡❄️, бодрит с первой тяги'),
(98, 25, 'ua', 'Рідина ELFLIQ Elfbull Ice', 'ELFLIQ Elfbull Ice – енергетичний смак з крижаним ефектом ⚡❄️, бадьорить з першої тяги'),
(99, 25, 'pl', 'Liquid ELFLIQ Elfbull Ice', 'ELFLIQ Elfbull Ice – energetyczny smak z lodowym efektem ⚡❄️, pobudza od pierwszego łyku'),
(100, 25, 'en', 'ELFLIQ Elfbull Ice E-liquid', 'ELFLIQ Elfbull Ice – energy drink flavor with icy kick ⚡❄️, energizing from the first puff'),
(101, 26, 'ru', 'Одноразка Vozol Vista Strawberry Kiwi 40k', 'Vozol Vista Strawberry Kiwi 40k – клубника и киви 🍓🥝, сладкий и тропически свежий вкус, 5% никотина'),
(102, 26, 'ua', 'Одноразка Vozol Vista Strawberry Kiwi 40k', 'Vozol Vista Strawberry Kiwi 40k – полуниця та ківі 🍓🥝, солодкий і тропічно свіжий смак, 5% нікотину'),
(103, 26, 'pl', 'Jednorazówka Vozol Vista Strawberry Kiwi 40k', 'Vozol Vista Strawberry Kiwi 40k – truskawka i kiwi 🍓🥝, słodki i tropikalnie świeży smak, 5% nikotyny'),
(104, 26, 'en', 'Vozol Vista Strawberry Kiwi 40k Disposable', 'Vozol Vista Strawberry Kiwi 40k – strawberry and kiwi 🍓🥝, sweet and tropical fresh, 5% nicotine'),
(105, 27, 'ru', 'Одноразка Vozol Vista Watermelon Bubble Gum 40k', 'Vozol Vista Watermelon Bubble Gum 40k – сочный арбуз с жевательной сладостью 🍉, мягкий и насыщенный, 5% никотина'),
(106, 27, 'ua', 'Одноразка Vozol Vista Watermelon Bubble Gum 40k', 'Vozol Vista Watermelon Bubble Gum 40k – соковитий кавун із жувальною солодкістю 🍉, м’яко та насичено, 5% нікотину'),
(107, 27, 'pl', 'Jednorazówka Vozol Vista Watermelon Bubble Gum 40k', 'Vozol Vista Watermelon Bubble Gum 40k – soczysty arbuz z nutą gumy balonowej 🍉, gładko i intensywnie, 5% nikotyny'),
(108, 27, 'en', 'Vozol Vista Watermelon Bubble Gum 40k Disposable', 'Vozol Vista Watermelon Bubble Gum 40k – juicy watermelon with bubblegum sweetness 🍉, smooth and rich, 5% nicotine'),
(109, 28, 'ru', 'Одноразка Vozol Vista Peach Berry 40k', 'Vozol Vista Peach Berry 40k – микс спелого персика и ягод 🍑🍓, мягкий, свежий и сладкий вкус, 5% никотина'),
(110, 28, 'ua', 'Одноразка Vozol Vista Peach Berry 40k', 'Vozol Vista Peach Berry 40k – мікс стиглого персика та ягід 🍑🍓, м’який, свіжий та солодкий смак, 5% нікотину'),
(111, 28, 'pl', 'Jednorazówka Vozol Vista Peach Berry 40k', 'Vozol Vista Peach Berry 40k – mieszanka dojrzałej brzoskwini i jagód 🍑🍓, łagodny, świeży i słodki smak, 5% nikotyny'),
(112, 28, 'en', 'Vozol Vista Peach Berry 40k Disposable', 'Vozol Vista Peach Berry 40k – ripe peach and berries blend 🍑🍓, smooth, fresh and sweet, 5% nicotine'),
(113, 29, 'ru', 'Одноразка ELFBAR GH 33 PRO Kiwi Pineapple Peach 40k', 'ELFBAR GH 33 PRO Kiwi Pineapple Peach 40k – киви, ананас и персик 🥝🍍🍑, тропический взрыв вкуса, 5% никотина'),
(114, 29, 'ua', 'Одноразка ELFBAR GH 33 PRO Kiwi Pineapple Peach 40k', 'ELFBAR GH 33 PRO Kiwi Pineapple Peach 40k – ківі, ананас та персик 🥝🍍🍑, тропічний вибух смаку, 5% нікотину'),
(115, 29, 'pl', 'Jednorazówka ELFBAR GH 33 PRO Kiwi Pineapple Peach 40k', 'ELFBAR GH 33 PRO Kiwi Pineapple Peach 40k – kiwi, ananas i brzoskwinia 🥝🍍🍑, tropikalna eksplozja smaku, 5% nikotyny'),
(116, 29, 'en', 'ELFBAR GH 33 PRO Kiwi Pineapple Peach 40k Disposable', 'ELFBAR GH 33 PRO Kiwi Pineapple Peach 40k – kiwi, pineapple and peach 🥝🍍🍑, tropical flavor blast, 5% nicotine'),
(117, 30, 'ru', 'Одноразка ELFBAR GH 33 PRO Watermelon Ice 40k', 'ELFBAR GH 33 PRO Watermelon Ice 40k – арбуз с ледяным финишем 🍉❄️, свежо и сладко, 5% никотина'),
(118, 30, 'ua', 'Одноразка ELFBAR GH 33 PRO Watermelon Ice 40k', 'ELFBAR GH 33 PRO Watermelon Ice 40k – кавун із крижаним фінішем 🍉❄️, свіжо та солодко, 5% нікотину'),
(119, 30, 'pl', 'Jednorazówka ELFBAR GH 33 PRO Watermelon Ice 40k', 'ELFBAR GH 33 PRO Watermelon Ice 40k – arbuz z lodowym finiszem 🍉❄️, świeżo i słodko, 5% nikotyny'),
(120, 30, 'en', 'ELFBAR GH 33 PRO Watermelon Ice 40k Disposable', 'ELFBAR GH 33 PRO Watermelon Ice 40k – watermelon with icy finish 🍉❄️, fresh and sweet, 5% nicotine'),
(121, 31, 'ru', 'Одноразка ELFBAR GH 33 PRO Apple Kiwi Ice 40k', 'ELFBAR GH 33 PRO Apple Kiwi Ice 40k – яблоко и киви с холодной ноткой 🍏🥝❄️, освежает, 5% никотина'),
(122, 31, 'ua', 'Одноразка ELFBAR GH 33 PRO Apple Kiwi Ice 40k', 'ELFBAR GH 33 PRO Apple Kiwi Ice 40k – яблуко та ківі з холодним ефектом 🍏🥝❄️, освіжає, 5% нікотину'),
(123, 31, 'pl', 'Jednorazówka ELFBAR GH 33 PRO Apple Kiwi Ice 40k', 'ELFBAR GH 33 PRO Apple Kiwi Ice 40k – jabłko i kiwi z lodowym efektem 🍏🥝❄️, odświeża, 5% nikotyny'),
(124, 31, 'en', 'ELFBAR GH 33 PRO Apple Kiwi Ice 40k Disposable', 'ELFBAR GH 33 PRO Apple Kiwi Ice 40k – apple and kiwi with icy note 🍏🥝❄️, refreshing, 5% nicotine'),
(125, 32, 'ru', 'Одноразка ELFBAR LUSH KING PRO Starfruit Grape 40k', 'ELFBAR LUSH KING PRO Starfruit Grape 40k – карамбола и виноград 🌟🍇, сладко и свежо, 5% никотина'),
(126, 32, 'ua', 'Одноразка ELFBAR LUSH KING PRO Starfruit Grape 40k', 'ELFBAR LUSH KING PRO Starfruit Grape 40k – карамбола та виноград 🌟🍇, солодко та свіжо, 5% нікотину'),
(127, 32, 'pl', 'Jednorazówka ELFBAR LUSH KING PRO Starfruit Grape 40k', 'ELFBAR LUSH KING PRO Starfruit Grape 40k – karambola i winogrona 🌟🍇, słodko i świeżo, 5% nikotyny'),
(128, 32, 'en', 'ELFBAR LUSH KING PRO Starfruit Grape 40k Disposable', 'ELFBAR LUSH KING PRO Starfruit Grape 40k – starfruit and grape 🌟🍇, sweet and fresh, 5% nicotine'),
(129, 33, 'ru', 'Одноразка ELFBAR LUSH KING PRO Watermelon Ice 40k', 'ELFBAR LUSH KING PRO Watermelon Ice 40k – арбуз с ледяным финишем 🍉❄️, свежо и сладко, 5% никотина'),
(130, 33, 'ua', 'Одноразка ELFBAR LUSH KING PRO Watermelon Ice 40k', 'ELFBAR LUSH KING PRO Watermelon Ice 40k – кавун із крижаним фінішем 🍉❄️, свіжо та солодко, 5% нікотину'),
(131, 33, 'pl', 'Jednorazówka ELFBAR LUSH KING PRO Watermelon Ice 40k', 'ELFBAR LUSH KING PRO Watermelon Ice 40k – arbuz z lodowym finiszem 🍉❄️, świeżo i słodko, 5% nikotyny'),
(132, 33, 'en', 'ELFBAR LUSH KING PRO Watermelon Ice 40k Disposable', 'ELFBAR LUSH KING PRO Watermelon Ice 40k – watermelon with icy finish 🍉❄️, fresh and sweet, 5% nicotine'),
(133, 34, 'ru', 'Одноразка ELFBAR LUSH KING PRO Cherry Burst 40k', 'ELFBAR LUSH KING PRO Cherry Burst 40k – яркая вишня 🍒, сладко и с лёгкой кислинкой, 5% никотина'),
(134, 34, 'ua', 'Одноразка ELFBAR LUSH KING PRO Cherry Burst 40k', 'ELFBAR LUSH KING PRO Cherry Burst 40k – яскрава вишня 🍒, солодко та з легкою кислинкою, 5% нікотину'),
(135, 34, 'pl', 'Jednorazówka ELFBAR LUSH KING PRO Cherry Burst 40k', 'ELFBAR LUSH KING PRO Cherry Burst 40k – soczysta wiśnia 🍒, słodko z lekką kwaskowatością, 5% nikotyny'),
(136, 34, 'en', 'ELFBAR LUSH KING PRO Cherry Burst 40k Disposable', 'ELFBAR LUSH KING PRO Cherry Burst 40k – bright cherry 🍒, sweet with a light tang, 5% nicotine'),
(137, 35, 'ru', 'Одноразка ELFBAR LUSH KING PRO Pomegranate Burst 40k', 'ELFBAR LUSH KING PRO Pomegranate Burst 40k – сочный гранат 🍎, свежо и насыщенно, 5% никотина'),
(138, 35, 'ua', 'Одноразка ELFBAR LUSH KING PRO Pomegranate Burst 40k', 'ELFBAR LUSH KING PRO Pomegranate Burst 40k – соковитий гранат 🍎, свіжо та насичено, 5% нікотину'),
(139, 35, 'pl', 'Jednorazówka ELFBAR LUSH KING PRO Pomegranate Burst 40k', 'ELFBAR LUSH KING PRO Pomegranate Burst 40k – soczysta granat 🍎, świeżo i intensywnie, 5% nikotyny'),
(140, 35, 'en', 'ELFBAR LUSH KING PRO Pomegranate Burst 40k Disposable', 'ELFBAR LUSH KING PRO Pomegranate Burst 40k – juicy pomegranate 🍎, fresh and full, 5% nicotine'),
(141, 36, 'ru', 'Картриджи Vaporesso 2.0 3ml 0,6', 'Vaporesso XROS 2.0 3ml 0,6 – сменные картриджи на 3 мл, сетка 0,6 Ω, сбалансированный вкус и пар, совместимы с XROS‑устройствами (верхняя заправка) 🍃⚡'),
(142, 36, 'ua', 'Картриджі Vaporesso 2.0 3ml 0,6', 'Vaporesso XROS 2.0 3ml 0,6 – змінні картриджі на 3 мл, сітка 0,6 Ω, збалансований смак і пар, сумісні з XROS‑пристроями (верхнє заправляння) 🍃⚡'),
(143, 36, 'pl', 'Wkłady Vaporesso 2.0 3ml 0,6', 'Vaporesso XROS 2.0 3ml 0,6 – wymienne wkłady 3 ml, siatka 0,6 Ω, zrównoważony smak i para, kompatybilne z urządzeniami XROS (górne napełnianie) 🍃⚡'),
(144, 36, 'en', 'Vaporesso 2.0 Cartridge 3ml 0.6Ω', 'Vaporesso XROS 2.0 3ml 0.6Ω – replaceable cartridges 3 ml, mesh coil 0.6Ω, balanced flavor and vapor, fits XROS devices (top fill) 🍃⚡'),
(145, 37, 'ru', 'Картриджи Vaporesso 3.0 3ml 0,6', 'Vaporesso XROS 3.0 3ml 0,6 – обновлённые картриджи 3 мл с COREX 3.0 и 0,6 Ω, чистый вкус и стабильная парность 🍇💨'),
(146, 37, 'ua', 'Картриджі Vaporesso 3.0 3ml 0,6', 'Vaporesso XROS 3.0 3ml 0,6 – оновлені картриджі 3 мл з COREX 3.0 і 0,6 Ω, чистий смак і стабільний пар 🍇💨'),
(147, 37, 'pl', 'Wkłady Vaporesso 3.0 3ml 0,6', 'Vaporesso XROS 3.0 3ml 0,6 – odświeżone wkłady 3 ml z COREX 3.0 i 0,6 Ω, czysty smak i stabilna para 🍇💨'),
(148, 37, 'en', 'Vaporesso 3.0 Cartridge 3ml 0.6Ω', 'Vaporesso XROS 3.0 3ml 0.6Ω – upgraded 3 ml cartridges with COREX 3.0, mesh coil, clean flavor and steady vapor 🍇💨'),
(149, 38, 'ru', 'Под VAPORESSO Xros 5 - Opal White', 'VAPORESSO Xros 5 Opal White – pod‑система с батареей 1500 mAh, до 30 W, 3 ml картриджи, регулируемый airflow, яркий свежий вкус из любой жидкости ⚙️🔥 🍏🌀 '),
(150, 38, 'ua', 'Під VAPORESSO Xros 5 - Opal White', 'VAPORESSO Xros 5 Opal White – під‑система з батареєю 1500 mAh, до 30 W, 3 ml картриджі, регульований airflow, насичений смак ⚙️🔥 🍏🌀 '),
(151, 38, 'pl', 'Pod VAPORESSO Xros 5 - Opal White', 'VAPORESSO Xros 5 Opal White – pod z akumulatorem 1500 mAh, do 30 W, 3 ml wkłady, regulowany przepływ powietrza, intensywny smak ⚙️🔥 🍏🌀 '),
(152, 38, 'en', 'VAPORESSO Xros 5 - Opal White Pod', 'VAPORESSO Xros 5 Opal White – pod system with 1500 mAh battery, up to 30 W, 3 ml pods, adjustable airflow, rich flavor ⚙️🔥 🍏🌀 '),
(153, 39, 'ru', 'Под VAPORESSO Xros 5 - Grey Silk', 'VAPORESSO Xros 5 Grey Silk – стильный pod с 1500 mAh батареей, до 30 W, регулируемым airflow и объемом картриджа 3 ml 🌫️⚡🍇'),
(154, 39, 'ua', 'Під VAPORESSO Xros 5 - Grey Silk', 'VAPORESSO Xros 5 Grey Silk – стильний під із батареєю 1500 mAh, до 30 W, регульованим airflow та об’ємом картриджа 3 ml 🌫️⚡🍇'),
(155, 39, 'pl', 'Pod VAPORESSO Xros 5 - Grey Silk', 'VAPORESSO Xros 5 Grey Silk – stylowy pod z baterią 1500 mAh, do 30 W, regulowany przepływ powietrza i pojemność 3 ml 🌫️⚡🍇'),
(156, 39, 'en', 'VAPORESSO Xros 5 - Grey Silk Pod', 'VAPORESSO Xros 5 Grey Silk – stylish pod with 1500 mAh battery, up to 30 W, adjustable airflow and 3 ml pod capacity 🌫️⚡🍇'),
(157, 40, 'ru', 'Под VAPORESSO Xros 5 - Cosmic Black', 'VAPORESSO Xros 5 Cosmic Black – компактный мощный pod 1500 mAh, до 30 W, 3 ml картриджи, для MTL и RDL затяжек 🖤💨🍓'),
(158, 40, 'ua', 'Під VAPORESSO Xros 5 - Cosmic Black', 'VAPORESSO Xros 5 Cosmic Black – компактний потужний під 1500 mAh, до 30 W, 3 ml картриджі, для MTL та RDL затяжок 🖤💨🍓'),
(159, 40, 'pl', 'Pod VAPORESSO Xros 5 - Cosmic Black', 'VAPORESSO Xros 5 Cosmic Black – kompaktowy mocny pod 1500 mAh, do 30 W, 3 ml wkłady, do MTL i RDL 🖤💨🍓'),
(160, 40, 'en', 'VAPORESSO Xros 5 - Cosmic Black Pod', 'VAPORESSO Xros 5 Cosmic Black – compact powerful pod 1500 mAh, up to 30 W, 3 ml pods, for MTL & RDL vaping 🖤💨🍓');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `product_translations`
--
ALTER TABLE `product_translations`
  ADD PRIMARY KEY (`id`),
  ADD KEY `product_id` (`product_id`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `product_translations`
--
ALTER TABLE `product_translations`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=161;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `product_translations`
--
ALTER TABLE `product_translations`
  ADD CONSTRAINT `product_translations_ibfk_1` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
