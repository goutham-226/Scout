"""Seed the database with fixed demo data.

Run with:  python -m app.seed
Tables must already exist (created by Alembic migrations).
"""

import asyncio
from datetime import datetime, timedelta, timezone

from sqlalchemy import select, text

from app.db import SessionLocal, engine
from app.models import Customer, Orders, OrderStatus

CUSTOMERS = [
    (1, "Lukas Schmidt", "lukas@example.de", "gold"),
    (2, "Anna Müller", "anna@example.de", "standard"),
    (3, "Jonas Weber", "jonas@example.de", "standard"),
    (4, "Sophie Wagner", "sophie@example.de", "gold"),
    (5, "Felix Becker", "felix@example.de", "standard"),
    (6, "Marie Hoffmann", "marie@example.de", "standard"),
    (7, "Leon Schulz", "leon@example.de", "standard"),
    (8, "Emma Koch", "emma@example.de", "gold"),
    (9, "Paul Fischer", "paul@example.de", "standard"),
    (10, "Mia Meyer", "mia@example.de", "gold"),
    (11, "Ben Schneider", "ben@example.de", "standard"),
    (12, "Hannah Wolf", "hannah@example.de", "standard"),
    (13, "Elias Neumann", "elias@example.de", "standard"),
    (14, "Lena Schwarz", "lena@example.de", "gold"),
    (15, "Noah Zimmermann", "noah@example.de", "standard"),
    (16, "Clara Braun", "clara@example.de", "standard"),
    (17, "Finn Krüger", "finn@example.de", "standard"),
    (18, "Lea Hartmann", "lea@example.de", "gold"),
    (19, "Luis Lange", "luis@example.de", "standard"),
    (20, "Ida Schmitt", "ida@example.de", "standard"),
    (21, "Amelie Zimmermann", "amelie.zimmermann@example.de", "standard"),
    (22, "Laura Richter", "laura.richter@example.de", "standard"),
    (23, "Philipp Scholz", "philipp.scholz@example.de", "standard"),
    (24, "Julian Walter", "julian.walter@example.de", "standard"),
    (25, "Tobias Herrmann", "tobias.herrmann@example.de", "standard"),
    (26, "Giulia Neumann", "giulia.neumann@example.de", "standard"),
    (27, "Matthias Winkler", "matthias.winkler@example.de", "standard"),
    (28, "Sebastian Winkler", "sebastian.winkler@example.de", "standard"),
    (29, "Jan Berger", "jan.berger@example.de", "standard"),
    (30, "Julia König", "julia.koenig@example.de", "standard"),
    (31, "Julia Kaiser", "julia.kaiser@example.de", "standard"),
    (32, "Lukas Braun", "lukas.braun@example.de", "standard"),
    (33, "Sebastian Günther", "sebastian.guenther@example.de", "standard"),
    (34, "Zeynep Schwarz", "zeynep.schwarz@example.de", "standard"),
    (35, "Matthias Friedrich", "matthias.friedrich@example.de", "standard"),
    (36, "David Kaiser", "david.kaiser@example.de", "standard"),
    (37, "Philipp Schulze", "philipp.schulze@example.de", "standard"),
    (38, "Franziska Hartmann", "franziska.hartmann@example.de", "standard"),
    (39, "Ivan Vogel", "ivan.vogel@example.de", "standard"),
    (40, "Florian Hahn", "florian.hahn@example.de", "standard"),
    (41, "Tim Möller", "tim.moeller@example.de", "standard"),
    (42, "Jan Zimmermann", "jan.zimmermann@example.de", "standard"),
    (43, "Amelie Hahn", "amelie.hahn@example.de", "standard"),
    (44, "Franziska Schulze", "franziska.schulze@example.de", "standard"),
    (45, "Paula Scholz", "paula.scholz@example.de", "gold"),
    (46, "Ivan Maier", "ivan.maier@example.de", "gold"),
    (47, "Zeynep Winkler", "zeynep.winkler@example.de", "standard"),
    (48, "Sarah Meier", "sarah.meier@example.de", "standard"),
    (49, "Florian Schulze", "florian.schulze@example.de", "standard"),
    (50, "Greta Hartmann", "greta.hartmann@example.de", "standard"),
    (51, "Julian Hofmann", "julian.hofmann@example.de", "standard"),
    (52, "Yusuf Mayer", "yusuf.mayer@example.de", "standard"),
    (53, "Paula Fuchs", "paula.fuchs@example.de", "standard"),
    (54, "Matthias Berger", "matthias.berger@example.de", "standard"),
    (55, "David Möller", "david.moeller@example.de", "gold"),
    (56, "Tobias Jung", "tobias.jung@example.de", "standard"),
    (57, "Franziska Braun", "franziska.braun@example.de", "standard"),
    (58, "Theresa Neumann", "theresa.neumann@example.de", "standard"),
    (59, "Franziska Walter", "franziska.walter@example.de", "standard"),
    (60, "Florian Klein", "florian.klein@example.de", "standard"),
]

# (id, customer_id, item, amount_cents, status, created_days_ago, delivered_days_ago | None)
ORDERS = [
    (1, 1, "Kabellose Kopfhörer", 7999, OrderStatus.DELIVERED, 9, 3),
    (2, 1, "Mechanische Tastatur", 12999, OrderStatus.SHIPPED, 4, None),
    (3, 2, "Handyhülle", 1499, OrderStatus.DELIVERED, 6, 2),
    (4, 2, "4K-Monitor", 89999, OrderStatus.DELIVERED, 12, 5),
    (5, 3, "Laufschuhe", 5999, OrderStatus.PLACED, 1, None),
    (6, 3, "Kaffeemühle", 4599, OrderStatus.CANCELLED, 8, None),
    (7, 4, "Bluetooth-Lautsprecher", 4999, OrderStatus.DELIVERED, 30, 25),
    (8, 4, "Smartwatch", 24999, OrderStatus.DELIVERED, 420, 415),
    (9, 4, "E-Reader", 13999, OrderStatus.DELIVERED, 800, 795),
    (10, 5, "Rucksack", 6999, OrderStatus.REFUNDED, 40, 35),
    (11, 5, "Powerbank", 2999, OrderStatus.DELIVERED, 10, 7),
    (12, 5, "USB-C-Kabel", 999, OrderStatus.DELIVERED, 10, 7),
    (13, 6, "Saugroboter", 39999, OrderStatus.DELIVERED, 16, 14),
    (14, 6, "Standmixer", 50000, OrderStatus.DELIVERED, 5, 2),
    (15, 6, "Bürostuhl", 54999, OrderStatus.DELIVERED, 6, 3),
    (16, 8, "Espressomaschine", 34999, OrderStatus.DELIVERED, 2, 1),
    (17, 8, "Kaffeebohnen 1 kg", 1999, OrderStatus.DELIVERED, 2, 1),
    (18, 8, "Milchaufschäumer", 3999, OrderStatus.SHIPPED, 1, None),
    (19, 8, "Noise-Cancelling-Kopfhörer", 29999, OrderStatus.PLACED, 0, None),
    (20, 1, "Monitorhalterung", 3499, OrderStatus.DELIVERED, 60, 55),
    (21, 9, "Gaming-Maus", 5999, OrderStatus.DELIVERED, 14, 10),
    (22, 9, "Mauspad XXL", 1999, OrderStatus.DELIVERED, 14, 10),
    (23, 9, "Webcam Full HD", 6999, OrderStatus.SHIPPED, 3, None),
    (24, 10, "Tablet 11 Zoll", 44999, OrderStatus.DELIVERED, 20, 17),
    (25, 10, "Tablet-Hülle", 2499, OrderStatus.DELIVERED, 20, 17),
    (26, 10, "Eingabestift", 8999, OrderStatus.REFUNDED, 20, 17),
    (27, 10, "Luftreiniger", 19999, OrderStatus.DELIVERED, 95, 90),
    (28, 10, "Heizlüfter", 4999, OrderStatus.DELIVERED, 370, 366),
    (29, 11, "Trinkflasche", 1799, OrderStatus.DELIVERED, 7, 4),
    (30, 11, "Yogamatte", 2999, OrderStatus.CANCELLED, 5, None),
    (31, 11, "Kurzhantel-Set", 7999, OrderStatus.PLACED, 0, None),
    (32, 12, "Wasserkocher", 3499, OrderStatus.DELIVERED, 25, 21),
    (33, 12, "Toaster", 3999, OrderStatus.DELIVERED, 25, 21),
    (34, 12, "Pfannen-Set", 8999, OrderStatus.DELIVERED, 3, 1),
    (35, 13, "Grafikkarte", 64999, OrderStatus.SHIPPED, 2, None),
    (36, 13, "Netzteil 750 W", 11999, OrderStatus.DELIVERED, 11, 8),
    (37, 13, "SSD 2 TB", 14999, OrderStatus.DELIVERED, 11, 8),
    (38, 13, "Arbeitsspeicher 32 GB", 9999, OrderStatus.REFUNDED, 45, 41),
    (39, 14, "Kaffeevollautomat", 79999, OrderStatus.DELIVERED, 8, 5),
    (40, 14, "Entkalker", 1299, OrderStatus.DELIVERED, 8, 5),
    (41, 14, "Fernseher 55 Zoll", 69999, OrderStatus.DELIVERED, 200, 195),
    (42, 14, "Soundbar", 29999, OrderStatus.DELIVERED, 200, 194),
    (43, 14, "Wandhalterung TV", 3999, OrderStatus.PLACED, 1, None),
    (44, 15, "Fahrradhelm", 4999, OrderStatus.DELIVERED, 18, 15),
    (45, 15, "Fahrradschloss", 3499, OrderStatus.DELIVERED, 18, 15),
    (46, 15, "Fahrradlicht-Set", 2999, OrderStatus.CANCELLED, 9, None),
    (47, 16, "Duftkerzen-Set", 1999, OrderStatus.DELIVERED, 4, 2),
    (48, 16, "Bettwäsche", 4999, OrderStatus.SHIPPED, 2, None),
    (49, 16, "Stehlampe", 7999, OrderStatus.DELIVERED, 33, 29),
    (50, 17, "Bluetooth-Kopfhörer Sport", 8999, OrderStatus.DELIVERED, 13, 9),
    (51, 17, "Fitness-Tracker", 9999, OrderStatus.REFUNDED, 22, 19),
    (52, 17, "Smartphone", 59999, OrderStatus.DELIVERED, 6, 4),
    (53, 18, "Laptop 14 Zoll", 119999, OrderStatus.DELIVERED, 15, 12),
    (54, 18, "Laptoptasche", 3999, OrderStatus.DELIVERED, 15, 12),
    (55, 18, "USB-C-Dockingstation", 14999, OrderStatus.SHIPPED, 3, None),
    (56, 18, "Drucker", 17999, OrderStatus.DELIVERED, 500, 496),
    (57, 19, "Elektrische Zahnbürste", 6999, OrderStatus.DELIVERED, 10, 6),
    (58, 19, "Rasierer", 8999, OrderStatus.PLACED, 1, None),
    (59, 20, "Brettspiel", 3999, OrderStatus.DELIVERED, 27, 24),
    (60, 20, "Puzzle 1000 Teile", 1499, OrderStatus.CANCELLED, 12, None),
    (61, 33, "Kaffeebohnen 1 kg", 1999, OrderStatus.DELIVERED, 701, 695),
    (62, 30, "Druckerpatronen", 3499, OrderStatus.DELIVERED, 690, 684),
    (63, 45, "Druckerpatronen", 3499, OrderStatus.DELIVERED, 669, 665),
    (64, 53, "Powerbank", 2999, OrderStatus.DELIVERED, 656, 645),
    (65, 55, "4K-Monitor", 89999, OrderStatus.DELIVERED, 579, 572),
    (66, 50, "Smart-Home-Steckdose", 1999, OrderStatus.DELIVERED, 570, 565),
    (67, 37, "Displayschutzfolie", 899, OrderStatus.DELIVERED, 535, 531),
    (68, 47, "USB-C-Kabel", 999, OrderStatus.REFUNDED, 517, 515),
    (69, 23, "Trinkflasche", 1799, OrderStatus.REFUNDED, 504, 497),
    (70, 50, "Fitness-Tracker", 9999, OrderStatus.DELIVERED, 472, 467),
    (71, 51, "Ladegerät 65 W", 3999, OrderStatus.REFUNDED, 454, 449),
    (72, 37, "USB-C-Kabel", 999, OrderStatus.DELIVERED, 452, 450),
    (73, 31, "USB-C-Kabel", 999, OrderStatus.DELIVERED, 438, 436),
    (74, 37, "USB-C-Kabel", 999, OrderStatus.DELIVERED, 382, 375),
    (75, 51, "Webcam Full HD", 6299, OrderStatus.DELIVERED, 365, 363),
    (76, 50, "HDMI-Kabel", 1299, OrderStatus.DELIVERED, 328, 325),
    (77, 42, "Druckerpatronen", 3199, OrderStatus.DELIVERED, 316, 307),
    (78, 23, "Controller", 6999, OrderStatus.DELIVERED, 293, 289),
    (79, 50, "Kaffeebohnen 1 kg", 1999, OrderStatus.CANCELLED, 291, None),
    (80, 36, "Trinkflasche", 1799, OrderStatus.DELIVERED, 273, 261),
    (81, 22, "Mauspad", 1299, OrderStatus.DELIVERED, 248, 234),
    (82, 22, "USB-C-Kabel", 999, OrderStatus.DELIVERED, 217, 213),
    (83, 46, "Kaffeebohnen 1 kg", 1999, OrderStatus.DELIVERED, 216, 210),
    (84, 34, "Bluetooth-Lautsprecher", 4999, OrderStatus.DELIVERED, 170, 168),
    (85, 50, "Trinkflasche", 1799, OrderStatus.DELIVERED, 166, 164),
    (86, 37, "Bluetooth-Lautsprecher", 4999, OrderStatus.DELIVERED, 162, 160),
    (87, 42, "Kaffeebohnen 1 kg", 1999, OrderStatus.DELIVERED, 148, 146),
    (88, 59, "Handyhülle", 1499, OrderStatus.DELIVERED, 140, 138),
    (89, 47, "Kabellose Maus", 2999, OrderStatus.CANCELLED, 134, None),
    (90, 55, "Handyhülle", 1499, OrderStatus.DELIVERED, 131, 125),
    (91, 27, "Bluetooth-Lautsprecher", 4999, OrderStatus.DELIVERED, 129, 126),
    (92, 36, "WLAN-Router", 8999, OrderStatus.DELIVERED, 129, 125),
    (93, 45, "Kabellose Maus", 2999, OrderStatus.DELIVERED, 127, 122),
    (94, 58, "Ladegerät 65 W", 3999, OrderStatus.DELIVERED, 126, 122),
    (95, 54, "Toaster", 3999, OrderStatus.DELIVERED, 119, 117),
    (96, 37, "Batterien AA 12er", 799, OrderStatus.DELIVERED, 118, 116),
    (97, 32, "Smartphone", 59999, OrderStatus.DELIVERED, 108, 107),
    (98, 26, "WLAN-Router", 8999, OrderStatus.DELIVERED, 107, 105),
    (99, 24, "Espressomaschine", 34999, OrderStatus.REFUNDED, 105, 100),
    (100, 24, "Kaffeebohnen 1 kg", 1999, OrderStatus.DELIVERED, 105, 102),
    (101, 26, "Mauspad", 1299, OrderStatus.CANCELLED, 100, None),
    (102, 24, "Smart-Home-Steckdose", 1999, OrderStatus.DELIVERED, 96, 93),
    (103, 24, "Batterien AA 12er", 799, OrderStatus.DELIVERED, 95, 93),
    (104, 46, "Kabellose Kopfhörer", 7999, OrderStatus.DELIVERED, 92, 88),
    (105, 50, "Ladegerät 65 W", 3999, OrderStatus.DELIVERED, 92, 90),
    (106, 55, "Saugroboter", 39999, OrderStatus.DELIVERED, 90, 87),
    (107, 24, "Displayschutzfolie", 899, OrderStatus.DELIVERED, 88, 85),
    (108, 27, "Smart-Home-Steckdose", 1999, OrderStatus.DELIVERED, 88, 81),
    (109, 22, "Mauspad", 1199, OrderStatus.DELIVERED, 85, 78),
    (110, 57, "USB-C-Kabel", 999, OrderStatus.CANCELLED, 81, None),
    (111, 37, "HDMI-Kabel", 1299, OrderStatus.DELIVERED, 77, 74),
    (112, 55, "Trinkflasche", 1799, OrderStatus.DELIVERED, 75, 71),
    (113, 32, "Kabellose Kopfhörer", 7999, OrderStatus.DELIVERED, 73, 72),
    (114, 37, "HDMI-Kabel", 1299, OrderStatus.DELIVERED, 68, 63),
    (115, 37, "Fitness-Tracker", 9999, OrderStatus.DELIVERED, 66, 62),
    (116, 45, "Kaffeebohnen 1 kg", 1799, OrderStatus.REFUNDED, 62, 60),
    (117, 59, "Handyhülle", 1499, OrderStatus.DELIVERED, 60, 56),
    (118, 34, "HDMI-Kabel", 1299, OrderStatus.DELIVERED, 57, 53),
    (119, 55, "Kaffeebohnen 1 kg", 1999, OrderStatus.SHIPPED, 56, None),
    (120, 53, "Handyhülle", 1499, OrderStatus.DELIVERED, 54, 51),
    (121, 44, "Webcam Full HD", 6999, OrderStatus.DELIVERED, 53, 49),
    (122, 24, "Bluetooth-Lautsprecher", 4999, OrderStatus.REFUNDED, 51, 43),
    (123, 52, "Mechanische Tastatur", 12999, OrderStatus.SHIPPED, 50, None),
    (124, 37, "USB-C-Kabel", 999, OrderStatus.DELIVERED, 49, 43),
    (125, 37, "Trinkflasche", 1799, OrderStatus.DELIVERED, 47, 42),
    (126, 53, "Displayschutzfolie", 899, OrderStatus.DELIVERED, 46, 44),
    (127, 54, "Smart-Home-Steckdose", 1999, OrderStatus.DELIVERED, 44, 42),
    (128, 45, "Kabellose Kopfhörer", 7999, OrderStatus.DELIVERED, 43, 37),
    (129, 24, "Displayschutzfolie", 899, OrderStatus.CANCELLED, 40, None),
    (130, 29, "Bürostuhl", 54999, OrderStatus.DELIVERED, 40, 34),
    (131, 35, "Trinkflasche", 1799, OrderStatus.DELIVERED, 39, 24),
    (132, 59, "Displayschutzfolie", 899, OrderStatus.CANCELLED, 39, None),
    (133, 60, "Tablet 11 Zoll", 44999, OrderStatus.DELIVERED, 38, 32),
    (134, 36, "Ladegerät 65 W", 3999, OrderStatus.DELIVERED, 36, 32),
    (135, 54, "Fitness-Tracker", 9999, OrderStatus.DELIVERED, 35, 34),
    (136, 24, "Displayschutzfolie", 899, OrderStatus.DELIVERED, 33, 28),
    (137, 46, "Mechanische Tastatur", 12999, OrderStatus.DELIVERED, 33, 30),
    (138, 28, "Kabellose Kopfhörer", 6399, OrderStatus.DELIVERED, 31, 25),
    (139, 31, "Kaffeebohnen 1 kg", 1499, OrderStatus.DELIVERED, 31, 28),
    (140, 36, "Powerbank", 2699, OrderStatus.DELIVERED, 31, 28),
    (141, 53, "USB-C-Kabel", 799, OrderStatus.DELIVERED, 31, 26),
    (142, 38, "Trinkflasche", 1499, OrderStatus.DELIVERED, 30, 28),
    (143, 55, "Mauspad", 1199, OrderStatus.DELIVERED, 30, 28),
    (144, 28, "USB-C-Kabel", 799, OrderStatus.DELIVERED, 29, 24),
    (145, 28, "Smart-Home-Steckdose", 1799, OrderStatus.DELIVERED, 29, 24),
    (146, 39, "USB-C-Kabel", 799, OrderStatus.DELIVERED, 29, 25),
    (147, 50, "Kaffeebohnen 1 kg", 1499, OrderStatus.DELIVERED, 29, 26),
    (148, 28, "Smart-Home-Steckdose", 1599, OrderStatus.DELIVERED, 28, 24),
    (149, 34, "Kaffeebohnen 1 kg", 1799, OrderStatus.DELIVERED, 28, 21),
    (150, 34, "WLAN-Router", 8999, OrderStatus.DELIVERED, 28, 19),
    (151, 37, "Batterien AA 12er", 699, OrderStatus.DELIVERED, 28, 25),
    (152, 28, "Trinkflasche", 1599, OrderStatus.DELIVERED, 27, 23),
    (153, 53, "Noise-Cancelling-Kopfhörer", 25499, OrderStatus.REFUNDED, 27, 14),
    (154, 39, "Mauspad", 1199, OrderStatus.CANCELLED, 26, None),
    (155, 42, "Kaffeebohnen 1 kg", 1799, OrderStatus.DELIVERED, 26, 23),
    (156, 45, "Wasserkocher", 3499, OrderStatus.SHIPPED, 26, None),
    (157, 24, "Fitness-Tracker", 9999, OrderStatus.DELIVERED, 24, 20),
    (158, 24, "Powerbank", 2999, OrderStatus.DELIVERED, 24, 19),
    (159, 50, "Wasserkocher", 3499, OrderStatus.SHIPPED, 24, None),
    (160, 49, "Batterien AA 12er", 799, OrderStatus.DELIVERED, 22, 20),
    (161, 29, "Displayschutzfolie", 899, OrderStatus.DELIVERED, 20, 16),
    (162, 34, "Spielkonsole", 49999, OrderStatus.DELIVERED, 19, 14),
    (163, 34, "HDMI-Kabel", 1299, OrderStatus.DELIVERED, 19, 8),
    (164, 37, "Displayschutzfolie", 899, OrderStatus.DELIVERED, 19, 16),
    (165, 49, "Noise-Cancelling-Kopfhörer", 29999, OrderStatus.DELIVERED, 19, 13),
    (166, 40, "Smart-Home-Steckdose", 1999, OrderStatus.DELIVERED, 18, 15),
    (167, 41, "Controller", 6999, OrderStatus.DELIVERED, 18, 14),
    (168, 60, "Mauspad", 1299, OrderStatus.DELIVERED, 18, 14),
    (169, 43, "Batterien AA 12er", 799, OrderStatus.DELIVERED, 16, 13),
    (170, 55, "Elektrische Zahnbürste", 6999, OrderStatus.DELIVERED, 16, 15),
    (171, 25, "Kaffeebohnen 1 kg", 1999, OrderStatus.DELIVERED, 15, 12),
    (172, 37, "Handyhülle", 1499, OrderStatus.DELIVERED, 14, 11),
    (173, 54, "Powerbank", 2999, OrderStatus.DELIVERED, 14, 9),
    (174, 50, "Kaffeebohnen 1 kg", 1999, OrderStatus.DELIVERED, 13, 12),
    (175, 22, "Powerbank", 2699, OrderStatus.REFUNDED, 12, 1),
    (176, 45, "USB-C-Kabel", 999, OrderStatus.DELIVERED, 12, 9),
    (177, 39, "Toaster", 3999, OrderStatus.DELIVERED, 11, 9),
    (178, 46, "Druckerpatronen", 3499, OrderStatus.DELIVERED, 11, 5),
    (179, 58, "USB-C-Kabel", 999, OrderStatus.DELIVERED, 11, 8),
    (180, 56, "USB-C-Kabel", 999, OrderStatus.DELIVERED, 10, 8),
    (181, 24, "Mechanische Tastatur", 12399, OrderStatus.DELIVERED, 9, 6),
    (182, 24, "Controller", 6999, OrderStatus.DELIVERED, 8, 5),
    (183, 24, "Kabellose Maus", 2999, OrderStatus.SHIPPED, 8, None),
    (184, 30, "Powerbank", 2999, OrderStatus.DELIVERED, 8, 2),
    (185, 34, "Kabellose Maus", 2999, OrderStatus.DELIVERED, 7, 5),
    (186, 40, "Powerbank", 2999, OrderStatus.DELIVERED, 7, 2),
    (187, 24, "Noise-Cancelling-Kopfhörer", 29999, OrderStatus.REFUNDED, 5, 2),
    (188, 59, "Ladegerät 65 W", 3999, OrderStatus.DELIVERED, 5, 4),
    (189, 31, "Displayschutzfolie", 899, OrderStatus.DELIVERED, 4, 2),
    (190, 33, "Kaffeebohnen 1 kg", 1999, OrderStatus.SHIPPED, 4, None),
    (191, 55, "Batterien AA 12er", 799, OrderStatus.DELIVERED, 4, 2),
    (192, 60, "Displayschutzfolie", 899, OrderStatus.DELIVERED, 4, 2),
    (193, 21, "Batterien AA 12er", 799, OrderStatus.SHIPPED, 3, None),
    (194, 24, "Bluetooth-Lautsprecher", 4999, OrderStatus.SHIPPED, 3, None),
    (195, 44, "Displayschutzfolie", 899, OrderStatus.REFUNDED, 3, 0),
    (196, 52, "Handyhülle", 1499, OrderStatus.SHIPPED, 2, None),
    (197, 23, "Druckerpatronen", 3499, OrderStatus.PLACED, 1, None),
    (198, 37, "Displayschutzfolie", 899, OrderStatus.SHIPPED, 1, None),
    (199, 48, "Wasserkocher", 3499, OrderStatus.SHIPPED, 1, None),
    (200, 51, "Wasserkocher", 3499, OrderStatus.SHIPPED, 1, None),
    (201, 53, "Trinkflasche", 1699, OrderStatus.PLACED, 1, None),
    (202, 28, "Tablet 11 Zoll", 42799, OrderStatus.SHIPPED, 0, None),
]


async def seed() -> None:
    try:
        async with SessionLocal() as db:
            # Insert only rows whose id isn't there yet, so new seed data can be
            # added to an already-seeded database without touching existing rows.
            existing_customers = set(await db.scalars(select(Customer.id)))
            existing_orders = set(await db.scalars(select(Orders.id)))
            new_customers = [c for c in CUSTOMERS if c[0] not in existing_customers]
            new_orders = [o for o in ORDERS if o[0] not in existing_orders]
            if not new_customers and not new_orders:
                print("Already seeded")
                return

            now = datetime.now(timezone.utc)

            def days_ago(n: int) -> datetime:
                return now - timedelta(days=n)

            db.add_all(
                Customer(id=cid, name=name, email=email, tier=tier)
                for cid, name, email, tier in new_customers
            )
            await db.flush()

            db.add_all(
                Orders(
                    id=oid,
                    customer_id=customer_id,
                    item=item,
                    amount_cents=amount_cents,
                    status=status,
                    created_at=days_ago(created),
                    delivered_at=days_ago(delivered) if delivered is not None else None,
                )
                for oid, customer_id, item, amount_cents, status, created, delivered in new_orders
            )
            await db.flush()

            # Fixed ids bypass the sequences; move them past MAX(id) so later
            # inserts don't collide.
            if engine.dialect.name == "postgresql":
                for table in ("customers", "orders"):
                    await db.execute(
                        text(
                            f"SELECT setval(pg_get_serial_sequence('{table}', 'id'), "
                            f"(SELECT MAX(id) FROM {table}))"
                        )
                    )

            await db.commit()
            print(f"Seeded {len(new_customers)} customers and {len(new_orders)} orders")
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed())
