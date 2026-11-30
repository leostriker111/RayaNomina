--
-- PostgreSQL database dump
--

\restrict AuIQNBnl5M1MD48zBo7ecg7cFRFGHaCuNUlfGgzfCVj2H7EJXCZOv1XrU4nmFF4

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: area; Type: TABLE DATA; Schema: public; Owner: -
--

SET SESSION AUTHORIZATION DEFAULT;

ALTER TABLE public.area DISABLE TRIGGER ALL;

COPY public.area (id_area, nombre) FROM stdin;
1	Producción
2	Mostrador
3	Reparto
4	Administración
\.


ALTER TABLE public.area ENABLE TRIGGER ALL;

--
-- Data for Name: bitacora; Type: TABLE DATA; Schema: public; Owner: -
--

ALTER TABLE public.bitacora DISABLE TRIGGER ALL;

COPY public.bitacora (id_bitacora, tabla, id_registro, accion, antes, despues, id_usuario_app, usuario_bd, fecha) FROM stdin;
1	empleado	1	ALTA	\N	{"nss": "40018801015", "rfc": "SARJ760204B1C", "curp": "SARJ760204HPLNXX01", "clabe": "072650000000000019", "correo": "jose.sanchez1@teocintle.example", "nombre": "José", "estatus": "ACTIVO", "id_area": 4, "id_jefe": null, "apellidos": "Sánchez Ramírez", "id_puesto": 8, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 1, "fecha_ingreso": "2015-03-02", "sindicalizado": false, "salario_diario": 1200.00, "numero_empleado": "E0001"}	\N	raya_app	2026-11-30 04:42:23.974577
2	empleado	2	ALTA	\N	{"nss": "50028802028", "rfc": "REGG770307C2D", "curp": "REGG770307MPLYXX02", "clabe": "014650000000000022", "correo": "guadalupe.reyes2@teocintle.example", "nombre": "Guadalupe", "estatus": "ACTIVO", "id_area": 4, "id_jefe": 1, "apellidos": "Reyes Gómez", "id_puesto": 7, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 2, "fecha_ingreso": "2020-11-03", "sindicalizado": false, "salario_diario": 480.00, "numero_empleado": "E0002"}	\N	raya_app	2026-11-30 04:42:24.061821
3	empleado	3	ALTA	\N	{"nss": "60038803031", "rfc": "GARJ780410D3E", "curp": "GARJ780410HPLRXX03", "clabe": "002650000000000034", "correo": "juan.garcia3@teocintle.example", "nombre": "Juan", "estatus": "ACTIVO", "id_area": 4, "id_jefe": 1, "apellidos": "García Reyes", "id_puesto": 7, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 3, "fecha_ingreso": "2021-04-04", "sindicalizado": false, "salario_diario": 480.00, "numero_empleado": "E0003"}	\N	raya_app	2026-11-30 04:42:24.148191
4	empleado	4	ALTA	\N	{"nss": "70048804044", "rfc": "RADR790513E4F", "curp": "RADR790513MPLMXX04", "clabe": "127650000000000045", "correo": "rosa.ramirez4@teocintle.example", "nombre": "Rosa", "estatus": "ACTIVO", "id_area": 1, "id_jefe": 1, "apellidos": "Ramírez Díaz", "id_puesto": 1, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 4, "fecha_ingreso": "2022-09-05", "sindicalizado": true, "salario_diario": 620.00, "numero_empleado": "E0004"}	\N	raya_app	2026-11-30 04:42:24.227199
5	empleado	5	ALTA	\N	{"nss": "80058805054", "rfc": "JIHL800616F5G", "curp": "JIHL800616HPLMXX05", "clabe": "012650000000000053", "correo": "luis.jimenez5@teocintle.example", "nombre": "Luis", "estatus": "ACTIVO", "id_area": 1, "id_jefe": 1, "apellidos": "Jiménez Hernández", "id_puesto": 1, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 5, "fecha_ingreso": "2023-02-06", "sindicalizado": true, "salario_diario": 620.00, "numero_empleado": "E0005"}	\N	raya_app	2026-11-30 04:42:24.311849
6	empleado	6	ALTA	\N	{"nss": "30068806063", "rfc": "MALA810719G6H", "curp": "MALA810719MPLRXN06", "clabe": "072650000000000064", "correo": "ana.martinez6@teocintle.example", "nombre": "Ana", "estatus": "ACTIVO", "id_area": 1, "id_jefe": 1, "apellidos": "Martínez López", "id_puesto": 1, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 6, "fecha_ingreso": "2024-07-07", "sindicalizado": true, "salario_diario": 620.00, "numero_empleado": "E0006"}	\N	raya_app	2026-11-30 04:42:24.393766
7	empleado	7	ALTA	\N	{"nss": "40078807076", "rfc": "CURM820822H7I", "curp": "CURM820822HPLXXX07", "clabe": null, "correo": "miguel.cruz7@teocintle.example", "nombre": "Miguel", "estatus": "ACTIVO", "id_area": 1, "id_jefe": 4, "apellidos": "Cruz Rodríguez", "id_puesto": 2, "fecha_baja": null, "forma_pago": "EFECTIVO", "id_empleado": 7, "fecha_ingreso": "2025-12-08", "sindicalizado": true, "salario_diario": 450.00, "numero_empleado": "E0007"}	\N	raya_app	2026-11-30 04:42:24.479438
8	empleado	8	ALTA	\N	{"nss": "50088808089", "rfc": "TOCC830925I8J", "curp": "TOCC830925MPLRRX08", "clabe": "002650000000000089", "correo": "carmen.torres8@teocintle.example", "nombre": "Carmen", "estatus": "ACTIVO", "id_area": 1, "id_jefe": 4, "apellidos": "Torres Cruz", "id_puesto": 2, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 8, "fecha_ingreso": "2018-05-09", "sindicalizado": true, "salario_diario": 450.00, "numero_empleado": "E0008"}	\N	raya_app	2026-11-30 04:42:24.560632
9	empleado	9	ALTA	\N	{"nss": "60098809092", "rfc": "LOMJ841001J9K", "curp": "LOMJ841001HPLPXX09", "clabe": "127650000000000090", "correo": "jorge.lopez9@teocintle.example", "nombre": "Jorge", "estatus": "ACTIVO", "id_area": 1, "id_jefe": 4, "apellidos": "López Morales", "id_puesto": 2, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 9, "fecha_ingreso": "2019-10-10", "sindicalizado": true, "salario_diario": 450.00, "numero_empleado": "E0009"}	\N	raya_app	2026-11-30 04:42:24.644802
10	empleado	10	ALTA	\N	{"nss": "70108810006", "rfc": "FOJL851104K0L", "curp": "FOJL851104MPLXXX00", "clabe": "012650000000000105", "correo": "laura.flores10@teocintle.example", "nombre": "Laura", "estatus": "ACTIVO", "id_area": 1, "id_jefe": 4, "apellidos": "Flores Jiménez", "id_puesto": 2, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 10, "fecha_ingreso": "2020-03-11", "sindicalizado": true, "salario_diario": 450.00, "numero_empleado": "E0010"}	\N	raya_app	2026-11-30 04:42:24.724018
11	empleado	11	ALTA	\N	{"nss": "80118811019", "rfc": "DIGP861207L1M", "curp": "DIGP861207HPLXXX01", "clabe": "072650000000000116", "correo": "pedro.diaz11@teocintle.example", "nombre": "Pedro", "estatus": "ACTIVO", "id_area": 1, "id_jefe": 4, "apellidos": "Díaz Gutiérrez", "id_puesto": 2, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 11, "fecha_ingreso": "2021-08-12", "sindicalizado": true, "salario_diario": 450.00, "numero_empleado": "E0011"}	\N	raya_app	2026-11-30 04:42:24.807391
12	empleado	12	ALTA	\N	{"nss": "30128812028", "rfc": "GOGP870110M2N", "curp": "GOGP870110MPLNXX02", "clabe": "014650000000000129", "correo": "patricia.gonzalez12@teocintle.example", "nombre": "Patricia", "estatus": "ACTIVO", "id_area": 1, "id_jefe": 4, "apellidos": "González García", "id_puesto": 2, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 12, "fecha_ingreso": "2022-01-13", "sindicalizado": true, "salario_diario": 450.00, "numero_empleado": "E0012"}	\N	raya_app	2026-11-30 04:42:24.890552
13	empleado	13	ALTA	\N	{"nss": "40138813031", "rfc": "GOGF880213N3O", "curp": "GOGF880213HPLMXR03", "clabe": "002650000000000131", "correo": "francisco.gomez13@teocintle.example", "nombre": "Francisco", "estatus": "ACTIVO", "id_area": 1, "id_jefe": 4, "apellidos": "Gómez González", "id_puesto": 2, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 13, "fecha_ingreso": "2023-06-14", "sindicalizado": true, "salario_diario": 450.00, "numero_empleado": "E0013"}	\N	raya_app	2026-11-30 04:42:25.078736
14	empleado	14	ALTA	\N	{"nss": "50148814044", "rfc": "GUSL890316O4P", "curp": "GUSL890316MPLTXX04", "clabe": null, "correo": "leticia.gutierrez14@teocintle.example", "nombre": "Leticia", "estatus": "ACTIVO", "id_area": 1, "id_jefe": 4, "apellidos": "Gutiérrez Sánchez", "id_puesto": 2, "fecha_baja": null, "forma_pago": "EFECTIVO", "id_empleado": 14, "fecha_ingreso": "2024-11-15", "sindicalizado": true, "salario_diario": 450.00, "numero_empleado": "E0014"}	\N	raya_app	2026-11-30 04:42:25.160007
15	empleado	15	ALTA	\N	{"nss": "60158815054", "rfc": "PEFR900419P5Q", "curp": "PEFR900419HPLRLX05", "clabe": "012650000000000150", "correo": "ricardo.perez15@teocintle.example", "nombre": "Ricardo", "estatus": "ACTIVO", "id_area": 1, "id_jefe": 4, "apellidos": "Pérez Flores", "id_puesto": 2, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 15, "fecha_ingreso": "2025-04-16", "sindicalizado": true, "salario_diario": 450.00, "numero_empleado": "E0015"}	\N	raya_app	2026-11-30 04:42:25.245722
16	empleado	16	ALTA	\N	{"nss": "70168816067", "rfc": "MOVV910522Q6R", "curp": "MOVV910522MPLRXX06", "clabe": "072650000000000161", "correo": "veronica.morales16@teocintle.example", "nombre": "Verónica", "estatus": "ACTIVO", "id_area": 1, "id_jefe": 4, "apellidos": "Morales Vázquez", "id_puesto": 2, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 16, "fecha_ingreso": "2018-09-17", "sindicalizado": true, "salario_diario": 450.00, "numero_empleado": "E0016"}	\N	raya_app	2026-11-30 04:42:25.32915
17	empleado	17	ALTA	\N	{"nss": "80178817070", "rfc": "RUTA920625R7S", "curp": "RUTA920625HPLXXL07", "clabe": "014650000000000174", "correo": "alejandro.ruiz17@teocintle.example", "nombre": "Alejandro", "estatus": "ACTIVO", "id_area": 1, "id_jefe": 4, "apellidos": "Ruiz Torres", "id_puesto": 3, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 17, "fecha_ingreso": "2019-02-18", "sindicalizado": true, "salario_diario": 315.04, "numero_empleado": "E0017"}	\N	raya_app	2026-11-30 04:42:25.414904
18	empleado	18	ALTA	\N	{"nss": "30188818089", "rfc": "RORS930701S8T", "curp": "RORS930701MPLDXX08", "clabe": "002650000000000186", "correo": "silvia.rodriguez18@teocintle.example", "nombre": "Silvia", "estatus": "ACTIVO", "id_area": 1, "id_jefe": 4, "apellidos": "Rodríguez Ruiz", "id_puesto": 3, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 18, "fecha_ingreso": "2020-07-19", "sindicalizado": true, "salario_diario": 315.04, "numero_empleado": "E0018"}	\N	raya_app	2026-11-30 04:42:25.497238
19	empleado	19	ALTA	\N	{"nss": "40198819092", "rfc": "VAMF940804T9U", "curp": "VAMF940804HPLZXX09", "clabe": "127650000000000197", "correo": "fernando.vazquez19@teocintle.example", "nombre": "Fernando", "estatus": "ACTIVO", "id_area": 1, "id_jefe": 4, "apellidos": "Vázquez Martínez", "id_puesto": 3, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 19, "fecha_ingreso": "2021-12-20", "sindicalizado": true, "salario_diario": 315.04, "numero_empleado": "E0019"}	\N	raya_app	2026-11-30 04:42:25.58134
20	empleado	20	ALTA	\N	{"nss": "50208820006", "rfc": "HEPM950907U0V", "curp": "HEPM950907MPLRXX00", "clabe": "012650000000000202", "correo": "maria.hernandez20@teocintle.example", "nombre": "María", "estatus": "ACTIVO", "id_area": 1, "id_jefe": 4, "apellidos": "Hernández Pérez", "id_puesto": 3, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 20, "fecha_ingreso": "2022-05-21", "sindicalizado": true, "salario_diario": 315.04, "numero_empleado": "E0020"}	\N	raya_app	2026-11-30 04:42:25.667539
21	empleado	21	ALTA	\N	{"nss": "60218821019", "rfc": "SARJ961010V1W", "curp": "SARJ961010HPLNXX01", "clabe": null, "correo": "jose.sanchez21@teocintle.example", "nombre": "José", "estatus": "ACTIVO", "id_area": 1, "id_jefe": 4, "apellidos": "Sánchez Ramírez", "id_puesto": 3, "fecha_baja": null, "forma_pago": "EFECTIVO", "id_empleado": 21, "fecha_ingreso": "2023-10-22", "sindicalizado": true, "salario_diario": 315.04, "numero_empleado": "E0021"}	\N	raya_app	2026-11-30 04:42:25.745205
22	empleado	22	ALTA	\N	{"nss": "70228822022", "rfc": "REGG971113W2X", "curp": "REGG971113MPLYXX02", "clabe": "014650000000000226", "correo": "guadalupe.reyes22@teocintle.example", "nombre": "Guadalupe", "estatus": "ACTIVO", "id_area": 1, "id_jefe": 4, "apellidos": "Reyes Gómez", "id_puesto": 3, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 22, "fecha_ingreso": "2024-03-23", "sindicalizado": true, "salario_diario": 315.04, "numero_empleado": "E0022"}	\N	raya_app	2026-11-30 04:42:25.829774
23	empleado	23	ALTA	\N	{"nss": "80238823035", "rfc": "GARJ981216X3Y", "curp": "GARJ981216HPLRXX03", "clabe": "002650000000000238", "correo": "juan.garcia23@teocintle.example", "nombre": "Juan", "estatus": "ACTIVO", "id_area": 2, "id_jefe": 1, "apellidos": "García Reyes", "id_puesto": 4, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 23, "fecha_ingreso": "2025-08-24", "sindicalizado": false, "salario_diario": 360.00, "numero_empleado": "E0023"}	\N	raya_app	2026-11-30 04:42:25.913468
24	empleado	24	ALTA	\N	{"nss": "30248824044", "rfc": "RADR990119Y4B", "curp": "RADR990119MPLMXX04", "clabe": "127650000000000249", "correo": "rosa.ramirez24@teocintle.example", "nombre": "Rosa", "estatus": "ACTIVO", "id_area": 2, "id_jefe": 1, "apellidos": "Ramírez Díaz", "id_puesto": 4, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 24, "fecha_ingreso": "2018-01-25", "sindicalizado": false, "salario_diario": 360.00, "numero_empleado": "E0024"}	\N	raya_app	2026-11-30 04:42:26.01169
25	empleado	25	ALTA	\N	{"nss": "40258825054", "rfc": "JIHL750222Z5C", "curp": "JIHL750222HPLMXX05", "clabe": "012650000000000257", "correo": "luis.jimenez25@teocintle.example", "nombre": "Luis", "estatus": "ACTIVO", "id_area": 2, "id_jefe": 1, "apellidos": "Jiménez Hernández", "id_puesto": 4, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 25, "fecha_ingreso": "2019-06-26", "sindicalizado": false, "salario_diario": 360.00, "numero_empleado": "E0025"}	\N	raya_app	2026-11-30 04:42:26.10055
26	empleado	26	ALTA	\N	{"nss": "50268826067", "rfc": "MALA760325A6D", "curp": "MALA760325MPLRXN06", "clabe": "072650000000000268", "correo": "ana.martinez26@teocintle.example", "nombre": "Ana", "estatus": "ACTIVO", "id_area": 2, "id_jefe": 1, "apellidos": "Martínez López", "id_puesto": 4, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 26, "fecha_ingreso": "2020-11-27", "sindicalizado": false, "salario_diario": 360.00, "numero_empleado": "E0026"}	\N	raya_app	2026-11-30 04:42:26.191178
27	empleado	27	ALTA	\N	{"nss": "60278827070", "rfc": "CURM770401B7E", "curp": "CURM770401HPLXXX07", "clabe": "014650000000000271", "correo": "miguel.cruz27@teocintle.example", "nombre": "Miguel", "estatus": "ACTIVO", "id_area": 2, "id_jefe": 1, "apellidos": "Cruz Rodríguez", "id_puesto": 4, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 27, "fecha_ingreso": "2021-04-28", "sindicalizado": false, "salario_diario": 360.00, "numero_empleado": "E0027"}	\N	raya_app	2026-11-30 04:42:26.27503
28	empleado	28	ALTA	\N	{"nss": "70288828083", "rfc": "TOCC780504C8F", "curp": "TOCC780504MPLRRX08", "clabe": null, "correo": "carmen.torres28@teocintle.example", "nombre": "Carmen", "estatus": "ACTIVO", "id_area": 2, "id_jefe": 1, "apellidos": "Torres Cruz", "id_puesto": 4, "fecha_baja": null, "forma_pago": "EFECTIVO", "id_empleado": 28, "fecha_ingreso": "2022-09-01", "sindicalizado": false, "salario_diario": 360.00, "numero_empleado": "E0028"}	\N	raya_app	2026-11-30 04:42:26.358075
29	empleado	29	ALTA	\N	{"nss": "80298829096", "rfc": "LOMJ790607D9G", "curp": "LOMJ790607HPLPXX09", "clabe": "127650000000000294", "correo": "jorge.lopez29@teocintle.example", "nombre": "Jorge", "estatus": "ACTIVO", "id_area": 2, "id_jefe": 1, "apellidos": "López Morales", "id_puesto": 4, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 29, "fecha_ingreso": "2023-02-02", "sindicalizado": false, "salario_diario": 360.00, "numero_empleado": "E0029"}	\N	raya_app	2026-11-30 04:42:26.437361
30	empleado	30	ALTA	\N	{"nss": "30308830006", "rfc": "FOJL800710E0H", "curp": "FOJL800710MPLXXX00", "clabe": "012650000000000309", "correo": "laura.flores30@teocintle.example", "nombre": "Laura", "estatus": "ACTIVO", "id_area": 2, "id_jefe": 1, "apellidos": "Flores Jiménez", "id_puesto": 4, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 30, "fecha_ingreso": "2024-07-03", "sindicalizado": false, "salario_diario": 360.00, "numero_empleado": "E0030"}	\N	raya_app	2026-11-30 04:42:26.515763
31	empleado	31	ALTA	\N	{"nss": "40318831019", "rfc": "DIGP810813F1I", "curp": "DIGP810813HPLXXX01", "clabe": "072650000000000310", "correo": "pedro.diaz31@teocintle.example", "nombre": "Pedro", "estatus": "ACTIVO", "id_area": 2, "id_jefe": 1, "apellidos": "Díaz Gutiérrez", "id_puesto": 5, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 31, "fecha_ingreso": "2025-12-04", "sindicalizado": false, "salario_diario": 390.00, "numero_empleado": "E0031"}	\N	raya_app	2026-11-30 04:42:26.603669
32	empleado	32	ALTA	\N	{"nss": "50328832022", "rfc": "GOGP820916G2J", "curp": "GOGP820916MPLNXX02", "clabe": "014650000000000323", "correo": "patricia.gonzalez32@teocintle.example", "nombre": "Patricia", "estatus": "ACTIVO", "id_area": 2, "id_jefe": 31, "apellidos": "González García", "id_puesto": 5, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 32, "fecha_ingreso": "2018-05-05", "sindicalizado": false, "salario_diario": 390.00, "numero_empleado": "E0032"}	\N	raya_app	2026-11-30 04:42:26.692553
33	empleado	33	ALTA	\N	{"nss": "60338833035", "rfc": "GOGF831019H3K", "curp": "GOGF831019HPLMXR03", "clabe": "002650000000000335", "correo": "francisco.gomez33@teocintle.example", "nombre": "Francisco", "estatus": "ACTIVO", "id_area": 2, "id_jefe": 31, "apellidos": "Gómez González", "id_puesto": 5, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 33, "fecha_ingreso": "2019-10-06", "sindicalizado": false, "salario_diario": 390.00, "numero_empleado": "E0033"}	\N	raya_app	2026-11-30 04:42:26.775882
34	empleado	34	ALTA	\N	{"nss": "70348834048", "rfc": "GUSL841122I4L", "curp": "GUSL841122MPLTXX04", "clabe": "127650000000000346", "correo": "leticia.gutierrez34@teocintle.example", "nombre": "Leticia", "estatus": "ACTIVO", "id_area": 2, "id_jefe": 31, "apellidos": "Gutiérrez Sánchez", "id_puesto": 5, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 34, "fecha_ingreso": "2020-03-07", "sindicalizado": false, "salario_diario": 390.00, "numero_empleado": "E0034"}	\N	raya_app	2026-11-30 04:42:26.858535
35	empleado	35	ALTA	\N	{"nss": "80358835058", "rfc": "PEFR851225J5M", "curp": "PEFR851225HPLRLX05", "clabe": null, "correo": "ricardo.perez35@teocintle.example", "nombre": "Ricardo", "estatus": "ACTIVO", "id_area": 3, "id_jefe": 1, "apellidos": "Pérez Flores", "id_puesto": 6, "fecha_baja": null, "forma_pago": "EFECTIVO", "id_empleado": 35, "fecha_ingreso": "2021-08-08", "sindicalizado": true, "salario_diario": 400.00, "numero_empleado": "E0035"}	\N	raya_app	2026-11-30 04:42:26.940671
36	empleado	36	ALTA	\N	{"nss": "30368836067", "rfc": "MOVV860101K6N", "curp": "MOVV860101MPLRXX06", "clabe": "072650000000000365", "correo": "veronica.morales36@teocintle.example", "nombre": "Verónica", "estatus": "ACTIVO", "id_area": 3, "id_jefe": 35, "apellidos": "Morales Vázquez", "id_puesto": 6, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 36, "fecha_ingreso": "2022-01-09", "sindicalizado": true, "salario_diario": 400.00, "numero_empleado": "E0036"}	\N	raya_app	2026-11-30 04:42:27.022143
37	empleado	37	ALTA	\N	{"nss": "40378837070", "rfc": "RUTA870204L7O", "curp": "RUTA870204HPLXXL07", "clabe": "014650000000000378", "correo": "alejandro.ruiz37@teocintle.example", "nombre": "Alejandro", "estatus": "ACTIVO", "id_area": 3, "id_jefe": 35, "apellidos": "Ruiz Torres", "id_puesto": 6, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 37, "fecha_ingreso": "2023-06-10", "sindicalizado": true, "salario_diario": 400.00, "numero_empleado": "E0037"}	\N	raya_app	2026-11-30 04:42:27.103677
38	empleado	38	ALTA	\N	{"nss": "50388838083", "rfc": "RORS880307M8P", "curp": "RORS880307MPLDXX08", "clabe": "002650000000000380", "correo": "silvia.rodriguez38@teocintle.example", "nombre": "Silvia", "estatus": "ACTIVO", "id_area": 3, "id_jefe": 35, "apellidos": "Rodríguez Ruiz", "id_puesto": 6, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 38, "fecha_ingreso": "2024-11-11", "sindicalizado": true, "salario_diario": 400.00, "numero_empleado": "E0038"}	\N	raya_app	2026-11-30 04:42:27.190129
39	empleado	39	ALTA	\N	{"nss": "60398839096", "rfc": "VAMF890410N9Q", "curp": "VAMF890410HPLZXX09", "clabe": "127650000000000391", "correo": "fernando.vazquez39@teocintle.example", "nombre": "Fernando", "estatus": "ACTIVO", "id_area": 3, "id_jefe": 35, "apellidos": "Vázquez Martínez", "id_puesto": 6, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 39, "fecha_ingreso": "2025-04-12", "sindicalizado": true, "salario_diario": 400.00, "numero_empleado": "E0039"}	\N	raya_app	2026-11-30 04:42:27.276407
40	empleado	40	ALTA	\N	{"nss": "70408840000", "rfc": "HEPM900513O0R", "curp": "HEPM900513MPLRXX00", "clabe": "012650000000000406", "correo": "maria.hernandez40@teocintle.example", "nombre": "María", "estatus": "ACTIVO", "id_area": 3, "id_jefe": 35, "apellidos": "Hernández Pérez", "id_puesto": 6, "fecha_baja": null, "forma_pago": "TRANSFERENCIA", "id_empleado": 40, "fecha_ingreso": "2018-09-13", "sindicalizado": true, "salario_diario": 400.00, "numero_empleado": "E0040"}	\N	raya_app	2026-11-30 04:42:27.358278
41	usuario	1	ALTA	\N	{"rol": "DIRECCION", "activo": true, "correo": "direccion@teocintle.example", "nombre": "Elena Ruiz Gómez", "id_usuario": 1, "id_empleado": 1, "bloqueado_hasta": null, "codigo_vence_en": null, "intentos_fallidos": 0}	\N	raya_app	2026-11-30 04:42:27.526093
42	usuario	2	ALTA	\N	{"rol": "RH", "activo": true, "correo": "rh@teocintle.example", "nombre": "Gabriel Ortiz Luna", "id_usuario": 2, "id_empleado": 2, "bloqueado_hasta": null, "codigo_vence_en": null, "intentos_fallidos": 0}	\N	raya_app	2026-11-30 04:42:27.632082
43	usuario	3	ALTA	\N	{"rol": "NOMINAS", "activo": true, "correo": "nominas@teocintle.example", "nombre": "Sofía Medina Paz", "id_usuario": 3, "id_empleado": 3, "bloqueado_hasta": null, "codigo_vence_en": null, "intentos_fallidos": 0}	\N	raya_app	2026-11-30 04:42:27.731806
44	usuario	4	ALTA	\N	{"rol": "SUPERVISOR", "activo": true, "correo": "supervisor@teocintle.example", "nombre": "Tomás Bravo Rey", "id_usuario": 4, "id_empleado": 4, "bloqueado_hasta": null, "codigo_vence_en": null, "intentos_fallidos": 0}	\N	raya_app	2026-11-30 04:42:27.835198
45	usuario	5	ALTA	\N	{"rol": "EMPLEADO", "activo": true, "correo": "luis.jimenez5@teocintle.example", "nombre": "Luis Jiménez Hernández", "id_usuario": 5, "id_empleado": 5, "bloqueado_hasta": null, "codigo_vence_en": null, "intentos_fallidos": 0}	\N	raya_app	2026-11-30 04:42:27.938438
46	usuario	6	ALTA	\N	{"rol": "EMPLEADO", "activo": true, "correo": "laura.flores10@teocintle.example", "nombre": "Laura Flores Jiménez", "id_usuario": 6, "id_empleado": 10, "bloqueado_hasta": null, "codigo_vence_en": null, "intentos_fallidos": 0}	\N	raya_app	2026-11-30 04:42:28.03914
47	usuario	7	ALTA	\N	{"rol": "EMPLEADO", "activo": true, "correo": "silvia.rodriguez18@teocintle.example", "nombre": "Silvia Rodríguez Ruiz", "id_usuario": 7, "id_empleado": 18, "bloqueado_hasta": null, "codigo_vence_en": null, "intentos_fallidos": 0}	\N	raya_app	2026-11-30 04:42:28.142248
48	descuento	1	ALTA	\N	{"tipo": "INFONAVIT", "activo": true, "id_empleado": 6, "monto_total": null, "fecha_inicio": "2026-11-30", "id_descuento": 1, "monto_semanal": 185.40}	2	raya_app	2026-11-30 04:42:28.298191
49	descuento	2	ALTA	\N	{"tipo": "FONACOT", "activo": true, "id_empleado": 13, "monto_total": 1440.00, "fecha_inicio": "2026-11-30", "id_descuento": 2, "monto_semanal": 120.00}	2	raya_app	2026-11-30 04:42:28.347763
50	descuento	3	ALTA	\N	{"tipo": "PRESTAMO", "activo": true, "id_empleado": 11, "monto_total": 600.00, "fecha_inicio": "2026-11-30", "id_descuento": 3, "monto_semanal": 150.00}	2	raya_app	2026-11-30 04:42:28.5047
51	periodo	1	ALTA	\N	{"anio": 2026, "estado": "ABIERTO", "numero": 47, "fecha_fin": "2026-11-22", "fecha_pago": "2026-11-23", "id_periodo": 1, "id_usuario": null, "fecha_inicio": "2026-11-16", "autorizado_en": null, "motivo_rechazo": null}	3	raya_app	2026-11-30 04:42:28.623112
52	periodo	1	CAMBIO	{"anio": 2026, "estado": "ABIERTO", "numero": 47, "fecha_fin": "2026-11-22", "fecha_pago": "2026-11-23", "id_periodo": 1, "id_usuario": null, "fecha_inicio": "2026-11-16", "autorizado_en": null, "motivo_rechazo": null}	{"anio": 2026, "estado": "CALCULADO", "numero": 47, "fecha_fin": "2026-11-22", "fecha_pago": "2026-11-23", "id_periodo": 1, "id_usuario": null, "fecha_inicio": "2026-11-16", "autorizado_en": null, "motivo_rechazo": null}	3	raya_app	2026-11-30 04:42:29.257941
53	periodo	1	CAMBIO	{"anio": 2026, "estado": "CALCULADO", "numero": 47, "fecha_fin": "2026-11-22", "fecha_pago": "2026-11-23", "id_periodo": 1, "id_usuario": null, "fecha_inicio": "2026-11-16", "autorizado_en": null, "motivo_rechazo": null}	{"anio": 2026, "estado": "AUTORIZADO", "numero": 47, "fecha_fin": "2026-11-22", "fecha_pago": "2026-11-23", "id_periodo": 1, "id_usuario": 1, "fecha_inicio": "2026-11-16", "autorizado_en": "2026-11-30T04:42:29.360343", "motivo_rechazo": null}	1	raya_app	2026-11-30 04:42:29.360343
54	periodo	1	CAMBIO	{"anio": 2026, "estado": "AUTORIZADO", "numero": 47, "fecha_fin": "2026-11-22", "fecha_pago": "2026-11-23", "id_periodo": 1, "id_usuario": 1, "fecha_inicio": "2026-11-16", "autorizado_en": "2026-11-30T04:42:29.360343", "motivo_rechazo": null}	{"anio": 2026, "estado": "PAGADO", "numero": 47, "fecha_fin": "2026-11-22", "fecha_pago": "2026-11-23", "id_periodo": 1, "id_usuario": 1, "fecha_inicio": "2026-11-16", "autorizado_en": "2026-11-30T04:42:29.360343", "motivo_rechazo": null}	3	raya_app	2026-11-30 04:42:29.456542
55	periodo	2	ALTA	\N	{"anio": 2026, "estado": "ABIERTO", "numero": 48, "fecha_fin": "2026-11-29", "fecha_pago": "2026-11-30", "id_periodo": 2, "id_usuario": null, "fecha_inicio": "2026-11-23", "autorizado_en": null, "motivo_rechazo": null}	3	raya_app	2026-11-30 04:42:34.829699
56	periodo	2	CAMBIO	{"anio": 2026, "estado": "ABIERTO", "numero": 48, "fecha_fin": "2026-11-29", "fecha_pago": "2026-11-30", "id_periodo": 2, "id_usuario": null, "fecha_inicio": "2026-11-23", "autorizado_en": null, "motivo_rechazo": null}	{"anio": 2026, "estado": "CALCULADO", "numero": 48, "fecha_fin": "2026-11-29", "fecha_pago": "2026-11-30", "id_periodo": 2, "id_usuario": null, "fecha_inicio": "2026-11-23", "autorizado_en": null, "motivo_rechazo": null}	3	raya_app	2026-11-30 04:42:35.562137
57	periodo	2	CAMBIO	{"anio": 2026, "estado": "CALCULADO", "numero": 48, "fecha_fin": "2026-11-29", "fecha_pago": "2026-11-30", "id_periodo": 2, "id_usuario": null, "fecha_inicio": "2026-11-23", "autorizado_en": null, "motivo_rechazo": null}	{"anio": 2026, "estado": "AUTORIZADO", "numero": 48, "fecha_fin": "2026-11-29", "fecha_pago": "2026-11-30", "id_periodo": 2, "id_usuario": 1, "fecha_inicio": "2026-11-23", "autorizado_en": "2026-11-30T04:42:35.662503", "motivo_rechazo": null}	1	raya_app	2026-11-30 04:42:35.662503
58	periodo	2	CAMBIO	{"anio": 2026, "estado": "AUTORIZADO", "numero": 48, "fecha_fin": "2026-11-29", "fecha_pago": "2026-11-30", "id_periodo": 2, "id_usuario": 1, "fecha_inicio": "2026-11-23", "autorizado_en": "2026-11-30T04:42:35.662503", "motivo_rechazo": null}	{"anio": 2026, "estado": "PAGADO", "numero": 48, "fecha_fin": "2026-11-29", "fecha_pago": "2026-11-30", "id_periodo": 2, "id_usuario": 1, "fecha_inicio": "2026-11-23", "autorizado_en": "2026-11-30T04:42:35.662503", "motivo_rechazo": null}	3	raya_app	2026-11-30 04:42:35.757062
59	periodo	3	ALTA	\N	{"anio": 2026, "estado": "ABIERTO", "numero": 49, "fecha_fin": "2026-12-06", "fecha_pago": "2026-12-07", "id_periodo": 3, "id_usuario": null, "fecha_inicio": "2026-11-30", "autorizado_en": null, "motivo_rechazo": null}	3	raya_app	2026-11-30 04:42:40.636063
\.


ALTER TABLE public.bitacora ENABLE TRIGGER ALL;

--
-- Data for Name: puesto; Type: TABLE DATA; Schema: public; Owner: -
--

ALTER TABLE public.puesto DISABLE TRIGGER ALL;

COPY public.puesto (id_puesto, nombre, salario_minimo, salario_maximo) FROM stdin;
1	Maestro panadero	520.00	700.00
2	Panadero	380.00	520.00
3	Ayudante de horno	315.04	400.00
4	Vendedor de mostrador	315.04	420.00
5	Cajero	340.00	450.00
6	Repartidor	350.00	460.00
7	Auxiliar administrativo	420.00	600.00
8	Gerente	900.00	1400.00
\.


ALTER TABLE public.puesto ENABLE TRIGGER ALL;

--
-- Data for Name: empleado; Type: TABLE DATA; Schema: public; Owner: -
--

ALTER TABLE public.empleado DISABLE TRIGGER ALL;

COPY public.empleado (id_empleado, numero_empleado, nombre, apellidos, rfc, curp, nss, correo, fecha_ingreso, salario_diario, sindicalizado, forma_pago, clabe, estatus, fecha_baja, id_jefe, id_area, id_puesto) FROM stdin;
1	E0001	José	Sánchez Ramírez	SARJ760204B1C	SARJ760204HPLNXX01	40018801015	jose.sanchez1@teocintle.example	2015-03-02	1200.00	f	TRANSFERENCIA	072650000000000019	ACTIVO	\N	\N	4	8
2	E0002	Guadalupe	Reyes Gómez	REGG770307C2D	REGG770307MPLYXX02	50028802028	guadalupe.reyes2@teocintle.example	2020-11-03	480.00	f	TRANSFERENCIA	014650000000000022	ACTIVO	\N	1	4	7
3	E0003	Juan	García Reyes	GARJ780410D3E	GARJ780410HPLRXX03	60038803031	juan.garcia3@teocintle.example	2021-04-04	480.00	f	TRANSFERENCIA	002650000000000034	ACTIVO	\N	1	4	7
4	E0004	Rosa	Ramírez Díaz	RADR790513E4F	RADR790513MPLMXX04	70048804044	rosa.ramirez4@teocintle.example	2022-09-05	620.00	t	TRANSFERENCIA	127650000000000045	ACTIVO	\N	1	1	1
5	E0005	Luis	Jiménez Hernández	JIHL800616F5G	JIHL800616HPLMXX05	80058805054	luis.jimenez5@teocintle.example	2023-02-06	620.00	t	TRANSFERENCIA	012650000000000053	ACTIVO	\N	1	1	1
6	E0006	Ana	Martínez López	MALA810719G6H	MALA810719MPLRXN06	30068806063	ana.martinez6@teocintle.example	2024-07-07	620.00	t	TRANSFERENCIA	072650000000000064	ACTIVO	\N	1	1	1
7	E0007	Miguel	Cruz Rodríguez	CURM820822H7I	CURM820822HPLXXX07	40078807076	miguel.cruz7@teocintle.example	2025-12-08	450.00	t	EFECTIVO	\N	ACTIVO	\N	4	1	2
8	E0008	Carmen	Torres Cruz	TOCC830925I8J	TOCC830925MPLRRX08	50088808089	carmen.torres8@teocintle.example	2018-05-09	450.00	t	TRANSFERENCIA	002650000000000089	ACTIVO	\N	4	1	2
9	E0009	Jorge	López Morales	LOMJ841001J9K	LOMJ841001HPLPXX09	60098809092	jorge.lopez9@teocintle.example	2019-10-10	450.00	t	TRANSFERENCIA	127650000000000090	ACTIVO	\N	4	1	2
10	E0010	Laura	Flores Jiménez	FOJL851104K0L	FOJL851104MPLXXX00	70108810006	laura.flores10@teocintle.example	2020-03-11	450.00	t	TRANSFERENCIA	012650000000000105	ACTIVO	\N	4	1	2
11	E0011	Pedro	Díaz Gutiérrez	DIGP861207L1M	DIGP861207HPLXXX01	80118811019	pedro.diaz11@teocintle.example	2021-08-12	450.00	t	TRANSFERENCIA	072650000000000116	ACTIVO	\N	4	1	2
12	E0012	Patricia	González García	GOGP870110M2N	GOGP870110MPLNXX02	30128812028	patricia.gonzalez12@teocintle.example	2022-01-13	450.00	t	TRANSFERENCIA	014650000000000129	ACTIVO	\N	4	1	2
13	E0013	Francisco	Gómez González	GOGF880213N3O	GOGF880213HPLMXR03	40138813031	francisco.gomez13@teocintle.example	2023-06-14	450.00	t	TRANSFERENCIA	002650000000000131	ACTIVO	\N	4	1	2
14	E0014	Leticia	Gutiérrez Sánchez	GUSL890316O4P	GUSL890316MPLTXX04	50148814044	leticia.gutierrez14@teocintle.example	2024-11-15	450.00	t	EFECTIVO	\N	ACTIVO	\N	4	1	2
15	E0015	Ricardo	Pérez Flores	PEFR900419P5Q	PEFR900419HPLRLX05	60158815054	ricardo.perez15@teocintle.example	2025-04-16	450.00	t	TRANSFERENCIA	012650000000000150	ACTIVO	\N	4	1	2
16	E0016	Verónica	Morales Vázquez	MOVV910522Q6R	MOVV910522MPLRXX06	70168816067	veronica.morales16@teocintle.example	2018-09-17	450.00	t	TRANSFERENCIA	072650000000000161	ACTIVO	\N	4	1	2
17	E0017	Alejandro	Ruiz Torres	RUTA920625R7S	RUTA920625HPLXXL07	80178817070	alejandro.ruiz17@teocintle.example	2019-02-18	315.04	t	TRANSFERENCIA	014650000000000174	ACTIVO	\N	4	1	3
18	E0018	Silvia	Rodríguez Ruiz	RORS930701S8T	RORS930701MPLDXX08	30188818089	silvia.rodriguez18@teocintle.example	2020-07-19	315.04	t	TRANSFERENCIA	002650000000000186	ACTIVO	\N	4	1	3
19	E0019	Fernando	Vázquez Martínez	VAMF940804T9U	VAMF940804HPLZXX09	40198819092	fernando.vazquez19@teocintle.example	2021-12-20	315.04	t	TRANSFERENCIA	127650000000000197	ACTIVO	\N	4	1	3
20	E0020	María	Hernández Pérez	HEPM950907U0V	HEPM950907MPLRXX00	50208820006	maria.hernandez20@teocintle.example	2022-05-21	315.04	t	TRANSFERENCIA	012650000000000202	ACTIVO	\N	4	1	3
21	E0021	José	Sánchez Ramírez	SARJ961010V1W	SARJ961010HPLNXX01	60218821019	jose.sanchez21@teocintle.example	2023-10-22	315.04	t	EFECTIVO	\N	ACTIVO	\N	4	1	3
22	E0022	Guadalupe	Reyes Gómez	REGG971113W2X	REGG971113MPLYXX02	70228822022	guadalupe.reyes22@teocintle.example	2024-03-23	315.04	t	TRANSFERENCIA	014650000000000226	ACTIVO	\N	4	1	3
23	E0023	Juan	García Reyes	GARJ981216X3Y	GARJ981216HPLRXX03	80238823035	juan.garcia23@teocintle.example	2025-08-24	360.00	f	TRANSFERENCIA	002650000000000238	ACTIVO	\N	1	2	4
24	E0024	Rosa	Ramírez Díaz	RADR990119Y4B	RADR990119MPLMXX04	30248824044	rosa.ramirez24@teocintle.example	2018-01-25	360.00	f	TRANSFERENCIA	127650000000000249	ACTIVO	\N	1	2	4
25	E0025	Luis	Jiménez Hernández	JIHL750222Z5C	JIHL750222HPLMXX05	40258825054	luis.jimenez25@teocintle.example	2019-06-26	360.00	f	TRANSFERENCIA	012650000000000257	ACTIVO	\N	1	2	4
26	E0026	Ana	Martínez López	MALA760325A6D	MALA760325MPLRXN06	50268826067	ana.martinez26@teocintle.example	2020-11-27	360.00	f	TRANSFERENCIA	072650000000000268	ACTIVO	\N	1	2	4
27	E0027	Miguel	Cruz Rodríguez	CURM770401B7E	CURM770401HPLXXX07	60278827070	miguel.cruz27@teocintle.example	2021-04-28	360.00	f	TRANSFERENCIA	014650000000000271	ACTIVO	\N	1	2	4
28	E0028	Carmen	Torres Cruz	TOCC780504C8F	TOCC780504MPLRRX08	70288828083	carmen.torres28@teocintle.example	2022-09-01	360.00	f	EFECTIVO	\N	ACTIVO	\N	1	2	4
29	E0029	Jorge	López Morales	LOMJ790607D9G	LOMJ790607HPLPXX09	80298829096	jorge.lopez29@teocintle.example	2023-02-02	360.00	f	TRANSFERENCIA	127650000000000294	ACTIVO	\N	1	2	4
30	E0030	Laura	Flores Jiménez	FOJL800710E0H	FOJL800710MPLXXX00	30308830006	laura.flores30@teocintle.example	2024-07-03	360.00	f	TRANSFERENCIA	012650000000000309	ACTIVO	\N	1	2	4
31	E0031	Pedro	Díaz Gutiérrez	DIGP810813F1I	DIGP810813HPLXXX01	40318831019	pedro.diaz31@teocintle.example	2025-12-04	390.00	f	TRANSFERENCIA	072650000000000310	ACTIVO	\N	1	2	5
32	E0032	Patricia	González García	GOGP820916G2J	GOGP820916MPLNXX02	50328832022	patricia.gonzalez32@teocintle.example	2018-05-05	390.00	f	TRANSFERENCIA	014650000000000323	ACTIVO	\N	31	2	5
33	E0033	Francisco	Gómez González	GOGF831019H3K	GOGF831019HPLMXR03	60338833035	francisco.gomez33@teocintle.example	2019-10-06	390.00	f	TRANSFERENCIA	002650000000000335	ACTIVO	\N	31	2	5
34	E0034	Leticia	Gutiérrez Sánchez	GUSL841122I4L	GUSL841122MPLTXX04	70348834048	leticia.gutierrez34@teocintle.example	2020-03-07	390.00	f	TRANSFERENCIA	127650000000000346	ACTIVO	\N	31	2	5
35	E0035	Ricardo	Pérez Flores	PEFR851225J5M	PEFR851225HPLRLX05	80358835058	ricardo.perez35@teocintle.example	2021-08-08	400.00	t	EFECTIVO	\N	ACTIVO	\N	1	3	6
36	E0036	Verónica	Morales Vázquez	MOVV860101K6N	MOVV860101MPLRXX06	30368836067	veronica.morales36@teocintle.example	2022-01-09	400.00	t	TRANSFERENCIA	072650000000000365	ACTIVO	\N	35	3	6
37	E0037	Alejandro	Ruiz Torres	RUTA870204L7O	RUTA870204HPLXXL07	40378837070	alejandro.ruiz37@teocintle.example	2023-06-10	400.00	t	TRANSFERENCIA	014650000000000378	ACTIVO	\N	35	3	6
38	E0038	Silvia	Rodríguez Ruiz	RORS880307M8P	RORS880307MPLDXX08	50388838083	silvia.rodriguez38@teocintle.example	2024-11-11	400.00	t	TRANSFERENCIA	002650000000000380	ACTIVO	\N	35	3	6
39	E0039	Fernando	Vázquez Martínez	VAMF890410N9Q	VAMF890410HPLZXX09	60398839096	fernando.vazquez39@teocintle.example	2025-04-12	400.00	t	TRANSFERENCIA	127650000000000391	ACTIVO	\N	35	3	6
40	E0040	María	Hernández Pérez	HEPM900513O0R	HEPM900513MPLRXX00	70408840000	maria.hernandez40@teocintle.example	2018-09-13	400.00	t	TRANSFERENCIA	012650000000000406	ACTIVO	\N	35	3	6
\.


ALTER TABLE public.empleado ENABLE TRIGGER ALL;

--
-- Data for Name: descuento; Type: TABLE DATA; Schema: public; Owner: -
--

ALTER TABLE public.descuento DISABLE TRIGGER ALL;

COPY public.descuento (id_descuento, tipo, monto_semanal, monto_total, fecha_inicio, activo, id_empleado) FROM stdin;
1	INFONAVIT	185.40	\N	2026-11-30	t	6
2	FONACOT	120.00	1440.00	2026-11-30	t	13
3	PRESTAMO	150.00	600.00	2026-11-30	t	11
\.


ALTER TABLE public.descuento ENABLE TRIGGER ALL;

--
-- Data for Name: usuario; Type: TABLE DATA; Schema: public; Owner: -
--

ALTER TABLE public.usuario DISABLE TRIGGER ALL;

COPY public.usuario (id_usuario, correo, nombre, hash_contrasena, rol, activo, intentos_fallidos, bloqueado_hasta, hash_codigo, codigo_vence_en, id_empleado) FROM stdin;
1	direccion@teocintle.example	Elena Ruiz Gómez	$argon2id$v=19$m=65536,t=3,p=4$8b4dnxmEUfpkahQq86zZNA$WEZr59Dhj3AXd3ATss7L12hZ44kaJkYpwpd1ngt9Jcw	DIRECCION	t	0	\N	\N	\N	1
2	rh@teocintle.example	Gabriel Ortiz Luna	$argon2id$v=19$m=65536,t=3,p=4$FyUMUuakUCJxZ9TtkQFgxQ$lqXLI4M+emfXs+aeqCLkyymx4eq/olhHnaLAAtA7e78	RH	t	0	\N	\N	\N	2
3	nominas@teocintle.example	Sofía Medina Paz	$argon2id$v=19$m=65536,t=3,p=4$BAi8+SwKfoEktLhzvgED8g$N27U/PAxvRhYAP8sou+fSedOzV4Ky+GSYPs4d1fwPm4	NOMINAS	t	0	\N	\N	\N	3
4	supervisor@teocintle.example	Tomás Bravo Rey	$argon2id$v=19$m=65536,t=3,p=4$m96DKcceoydSJOyFHVtvvA$RX1cz89++lM8MQFnKIqI6wmQ0gwJBdOrdPmbjATuBZI	SUPERVISOR	t	0	\N	\N	\N	4
5	luis.jimenez5@teocintle.example	Luis Jiménez Hernández	$argon2id$v=19$m=65536,t=3,p=4$MgPJGw/I4Wn+yfoUJTPmDg$xZ1E412VhCnr0ddAOYDwZrw1fS4GX5xTJIFkDWEaRG4	EMPLEADO	t	0	\N	\N	\N	5
6	laura.flores10@teocintle.example	Laura Flores Jiménez	$argon2id$v=19$m=65536,t=3,p=4$RLaZfdQpbevlwgVHzBYIhg$Skh0gDKna55aKH9CVqRm58VVIqxILOYl5zBDjMnY/WA	EMPLEADO	t	0	\N	\N	\N	10
7	silvia.rodriguez18@teocintle.example	Silvia Rodríguez Ruiz	$argon2id$v=19$m=65536,t=3,p=4$ddNoIvbk9XRxg6VEkqVWqA$NM4g+AC/z/Prb2aY6wKletsBE2D0002uGh85hTNXRsI	EMPLEADO	t	0	\N	\N	\N	18
\.


ALTER TABLE public.usuario ENABLE TRIGGER ALL;

--
-- Data for Name: periodo; Type: TABLE DATA; Schema: public; Owner: -
--

ALTER TABLE public.periodo DISABLE TRIGGER ALL;

COPY public.periodo (id_periodo, anio, numero, fecha_inicio, fecha_fin, fecha_pago, estado, autorizado_en, motivo_rechazo, id_usuario) FROM stdin;
1	2026	47	2026-11-16	2026-11-22	2026-11-23	PAGADO	2026-11-30 04:42:29.360343	\N	1
2	2026	48	2026-11-23	2026-11-29	2026-11-30	PAGADO	2026-11-30 04:42:35.662503	\N	1
3	2026	49	2026-11-30	2026-12-06	2026-12-07	ABIERTO	\N	\N	\N
\.


ALTER TABLE public.periodo ENABLE TRIGGER ALL;

--
-- Data for Name: recibo; Type: TABLE DATA; Schema: public; Owner: -
--

ALTER TABLE public.recibo DISABLE TRIGGER ALL;

COPY public.recibo (id_recibo, dias_pagados, salario_diario, sbc, total_percepciones, total_deducciones, neto, uuid_timbre, timbrado_en, id_empleado, id_periodo) FROM stdin;
1	7.0000	1200.00	1269.00	8400.00	1601.63	6798.37	9252c5bf-2d30-4bc5-8370-1f3bac5c7419	2026-11-30 04:42:29.456542	1	1
2	7.0000	480.00	506.98	3360.00	395.03	2964.97	2829bc45-9d7b-49fc-a253-c057e73bbd52	2026-11-30 04:42:29.456542	2	1
3	7.0000	480.00	506.30	3360.00	394.90	2965.10	5f8c43d7-f16e-4dbb-884b-8cb71a22ed72	2026-11-30 04:42:29.456542	3	1
4	7.0000	620.00	653.11	4340.00	652.61	3687.39	4e1b8e4c-685e-4218-97d2-3e92b6613770	2026-11-30 04:42:29.456542	4	1
5	7.0000	620.00	652.30	4340.00	652.47	3687.53	00ddfc79-416c-43d1-92b7-a568ce1d17ce	2026-11-30 04:42:29.456542	5	1
6	7.0000	620.00	651.43	4340.00	837.70	3502.30	822bf5d3-bda3-43c2-8509-e90815bbc47a	2026-11-30 04:42:29.456542	6	1
7	7.0000	450.00	472.19	3150.00	386.17	2763.83	5d0e8dde-8d76-49e6-8d93-30a72ccba170	2026-11-30 04:42:29.456542	7	1
8	5.8333	450.00	475.29	2624.99	180.00	2444.99	138d7cc8-1f18-4406-b7e2-173a9676b748	2026-11-30 04:42:29.456542	8	1
9	7.0000	450.00	475.29	3825.00	443.00	3382.00	863e15c5-931b-4a51-ae72-c778b16bf2d8	2026-11-30 04:42:29.456542	9	1
10	7.0000	450.00	475.29	3150.00	386.78	2763.22	8f9fde8a-9c2a-438d-a4b6-0cf142ec3ed5	2026-11-30 04:42:29.456542	10	1
11	7.0000	450.00	474.66	3150.00	536.67	2613.33	73237960-9614-4f0a-b2e2-934802bf7dbe	2026-11-30 04:42:29.456542	11	1
12	7.0000	450.00	474.03	3150.00	386.54	2763.46	3638f2b9-b329-4e7f-a00d-d428e672f956	2026-11-30 04:42:29.456542	12	1
13	7.0000	450.00	473.45	3150.00	506.42	2643.58	31835184-3ea3-49f5-a6aa-8802925da336	2026-11-30 04:42:29.456542	13	1
14	7.0000	450.00	472.82	3150.00	386.29	2763.71	f37a52c8-fb45-4995-b177-a41fae23e235	2026-11-30 04:42:29.456542	14	1
15	7.0000	450.00	472.19	3150.00	386.17	2763.83	8ea927c6-81a3-4921-b357-7e657870bd53	2026-11-30 04:42:29.456542	15	1
16	7.0000	450.00	475.29	3487.50	413.78	3073.72	0759558b-b9bb-45ba-bb5f-d731049eeaaf	2026-11-30 04:42:29.456542	16	1
17	7.0000	315.04	332.75	2205.28	0.00	2205.28	603ee3c1-1433-4e70-a8f1-2384d58bb1a7	2026-11-30 04:42:29.456542	17	1
18	7.0000	315.04	332.75	2205.28	0.00	2205.28	f693ddef-3957-4f15-8bd9-584d83e9853d	2026-11-30 04:42:29.456542	18	1
19	7.0000	315.04	331.86	2205.28	0.00	2205.28	dbba05b6-5b0b-484a-b219-616c27c84877	2026-11-30 04:42:29.456542	19	1
20	7.0000	315.04	331.86	2205.28	0.00	2205.28	93c35422-b71d-43b5-83c2-e486fa3a4d50	2026-11-30 04:42:29.456542	20	1
21	7.0000	315.04	331.45	2205.28	0.00	2205.28	d1997cba-a251-4dc7-b7b3-1c962d755567	2026-11-30 04:42:29.456542	21	1
22	7.0000	315.04	331.01	2205.28	0.00	2205.28	7fe77206-72bc-4a25-9bcf-4f1e9669df69	2026-11-30 04:42:29.456542	22	1
23	3.5000	360.00	377.75	1260.00	36.30	1223.70	381238d0-bd2a-4054-929a-7e67ee05b63e	2026-11-30 04:42:29.456542	23	1
24	7.0000	360.00	380.23	2520.00	132.18	2387.82	3a55ec2b-af9e-4a52-bad0-2d40f6a57a13	2026-11-30 04:42:29.456542	24	1
25	7.0000	360.00	380.23	2520.00	132.18	2387.82	c2f6d873-9ea8-4939-b40a-52316ce6908f	2026-11-30 04:42:29.456542	25	1
26	7.0000	360.00	379.73	2520.00	132.09	2387.91	b93c1f4b-d035-4dad-8c89-c7e798302d78	2026-11-30 04:42:29.456542	26	1
27	7.0000	360.00	379.73	2520.00	132.09	2387.91	25692e4c-aad1-4095-b852-72310e8ffb6e	2026-11-30 04:42:29.456542	27	1
28	7.0000	360.00	379.22	2520.00	131.98	2388.02	23df02da-0cc9-4a60-b038-c3da1979ac88	2026-11-30 04:42:29.456542	28	1
29	7.0000	360.00	378.76	2520.00	131.90	2388.10	6c32a985-823a-4f64-b179-39613e46fca5	2026-11-30 04:42:29.456542	29	1
30	7.0000	360.00	378.25	2520.00	131.81	2388.19	27f29adb-5b8f-4440-b46c-1ab9e27d61ae	2026-11-30 04:42:29.456542	30	1
31	7.0000	390.00	409.23	2730.00	283.99	2446.01	4974789d-c858-4398-b0a1-0695e3179625	2026-11-30 04:42:29.456542	31	1
32	7.0000	390.00	411.92	2730.00	284.52	2445.48	5df3077b-9391-4d21-8019-2d02b2c7e961	2026-11-30 04:42:29.456542	32	1
33	7.0000	390.00	411.92	2730.00	284.52	2445.48	5e548aae-bf62-4f49-9448-deb7a1712cbc	2026-11-30 04:42:29.456542	33	1
34	7.0000	390.00	411.92	2730.00	284.52	2445.48	58e45e5f-ef8e-41ef-9b06-14e3d7216859	2026-11-30 04:42:29.456542	34	1
35	7.0000	400.00	421.92	2800.00	322.09	2477.91	a1c2af50-e702-458f-a17f-b12eb2044f07	2026-11-30 04:42:29.456542	35	1
36	7.0000	400.00	421.36	2800.00	321.96	2478.04	ccf34b66-332e-441a-bacb-601a82725e5f	2026-11-30 04:42:29.456542	36	1
37	7.0000	400.00	420.84	2800.00	321.87	2478.13	1ff804b2-00c4-4337-9fa6-344a99a17c5b	2026-11-30 04:42:29.456542	37	1
38	7.0000	400.00	420.28	2800.00	321.76	2478.24	47101b56-35fa-44fa-a93d-156fb9903e43	2026-11-30 04:42:29.456542	38	1
39	7.0000	400.00	419.72	2800.00	321.66	2478.34	1c63abf2-726b-4922-a8de-7a983c8fcb8d	2026-11-30 04:42:29.456542	39	1
40	7.0000	400.00	422.48	2800.00	322.19	2477.81	127a4373-5d37-4ce8-a142-cdbf453a4686	2026-11-30 04:42:29.456542	40	1
41	7.0000	1200.00	1269.00	8400.00	1601.63	6798.37	e606ec5b-f76d-4e45-8fe7-b0a915a44edb	2026-11-30 04:42:35.757062	1	2
42	7.0000	480.00	506.98	3360.00	395.03	2964.97	dfd11389-4ddc-42ba-9392-c68ad0161f09	2026-11-30 04:42:35.757062	2	2
43	7.0000	480.00	506.30	3360.00	394.90	2965.10	8f9cd87f-f1e8-4cbb-a9b5-52c3a309ec35	2026-11-30 04:42:35.757062	3	2
44	7.0000	620.00	653.11	4340.00	652.61	3687.39	4ad243fa-5324-4436-9adc-cb7431b0fd8c	2026-11-30 04:42:35.757062	4	2
45	7.0000	620.00	652.30	4340.00	652.47	3687.53	f78e7a3d-7e76-4d45-a8ac-06ed7323f904	2026-11-30 04:42:35.757062	5	2
46	7.0000	620.00	651.43	4340.00	837.70	3502.30	f90c6b9d-4669-4193-8d1e-a190b51729d4	2026-11-30 04:42:35.757062	6	2
47	7.0000	450.00	472.19	3150.00	386.17	2763.83	88eb3706-3197-46e6-ad28-92b6d07e7774	2026-11-30 04:42:35.757062	7	2
48	5.8333	450.00	475.29	2624.99	180.00	2444.99	cb50c28c-ad4a-405e-a14a-6721e849e63c	2026-11-30 04:42:35.757062	8	2
49	7.0000	450.00	475.29	4331.25	503.48	3827.77	276b3a1e-abd8-462a-9968-2f6ac8358755	2026-11-30 04:42:35.757062	9	2
50	7.0000	450.00	475.29	3150.00	386.78	2763.22	91d1fb8b-12bf-4c95-88d7-48abff3b757e	2026-11-30 04:42:35.757062	10	2
51	7.0000	450.00	474.66	3150.00	536.67	2613.33	627bed9a-7919-4c30-af22-62076780c59d	2026-11-30 04:42:35.757062	11	2
52	7.0000	450.00	474.03	3150.00	386.54	2763.46	f4f8e942-6955-4970-be63-fcc12c03827d	2026-11-30 04:42:35.757062	12	2
53	7.0000	450.00	473.45	3150.00	506.42	2643.58	23d14480-2120-408f-abaf-c64a4976d637	2026-11-30 04:42:35.757062	13	2
54	7.0000	450.00	472.82	3150.00	386.29	2763.71	069fcb85-c8f8-4a29-86ff-58207141daa1	2026-11-30 04:42:35.757062	14	2
55	7.0000	450.00	472.19	3150.00	386.17	2763.83	5648da0e-c1db-4f60-b76b-515ddfc44b0b	2026-11-30 04:42:35.757062	15	2
56	7.0000	450.00	475.29	3487.50	413.78	3073.72	0fc42605-1b90-48f9-8262-a1544ba0dd18	2026-11-30 04:42:35.757062	16	2
57	7.0000	315.04	332.75	2205.28	0.00	2205.28	f60f9d82-714e-41de-ba00-b10581eb0ea7	2026-11-30 04:42:35.757062	17	2
58	7.0000	315.04	332.75	2205.28	0.00	2205.28	b6b8a861-bc95-461b-a137-c48653805731	2026-11-30 04:42:35.757062	18	2
59	7.0000	315.04	331.86	2205.28	0.00	2205.28	20019497-008d-45e9-874f-d6696b9cf2ce	2026-11-30 04:42:35.757062	19	2
60	7.0000	315.04	331.86	2205.28	0.00	2205.28	a8b46b32-4f15-46f8-8ca1-6a171fe16ead	2026-11-30 04:42:35.757062	20	2
61	7.0000	315.04	331.45	2205.28	0.00	2205.28	249935f3-73a3-48e2-a68a-96678a8a2e3c	2026-11-30 04:42:35.757062	21	2
62	7.0000	315.04	331.01	2205.28	0.00	2205.28	5188d21b-11eb-479a-bcc4-89cd44ac6eb3	2026-11-30 04:42:35.757062	22	2
63	3.5000	360.00	377.75	1260.00	36.30	1223.70	e0195990-cac9-4930-beb2-910307592de4	2026-11-30 04:42:35.757062	23	2
64	7.0000	360.00	380.23	2520.00	132.18	2387.82	001ae0a5-df95-4525-802e-1e2c36bbdec0	2026-11-30 04:42:35.757062	24	2
65	7.0000	360.00	380.23	2520.00	132.18	2387.82	1833c240-4f52-466f-aca5-a821226e919c	2026-11-30 04:42:35.757062	25	2
66	7.0000	360.00	379.73	2520.00	132.09	2387.91	d3aa8bc1-7e77-485e-8321-da1700d2df9a	2026-11-30 04:42:35.757062	26	2
67	7.0000	360.00	379.73	2520.00	132.09	2387.91	e25c4d14-d0a5-4c4c-84c0-430fa94c146f	2026-11-30 04:42:35.757062	27	2
68	7.0000	360.00	379.22	2520.00	131.98	2388.02	80cd9b91-1a3a-4bf0-a89a-3ff0b3d66aff	2026-11-30 04:42:35.757062	28	2
69	7.0000	360.00	378.76	2520.00	131.90	2388.10	77801b2f-ed6b-4c22-a295-f9490cb3c1a7	2026-11-30 04:42:35.757062	29	2
70	7.0000	360.00	378.25	2520.00	131.81	2388.19	af2cc058-5422-4fae-af1b-36d5772a852b	2026-11-30 04:42:35.757062	30	2
71	7.0000	390.00	409.23	2730.00	283.99	2446.01	8b6ebe14-e645-4c4d-8296-63fe33a7cef5	2026-11-30 04:42:35.757062	31	2
72	7.0000	390.00	411.92	2730.00	284.52	2445.48	c614d402-7f62-45b7-b0f5-3e5aa561087c	2026-11-30 04:42:35.757062	32	2
73	7.0000	390.00	411.92	2730.00	284.52	2445.48	dd64de54-40c9-49bf-806d-a41570108839	2026-11-30 04:42:35.757062	33	2
74	7.0000	390.00	411.92	2730.00	284.52	2445.48	5a5c9207-8215-47e3-96f7-75940cd0b90b	2026-11-30 04:42:35.757062	34	2
75	7.0000	400.00	421.92	2800.00	322.09	2477.91	1093ce89-55b4-4812-bfdd-a63ad51edc21	2026-11-30 04:42:35.757062	35	2
76	7.0000	400.00	421.36	2800.00	321.96	2478.04	3aab88ce-9225-45ba-8a9e-e14166b72b06	2026-11-30 04:42:35.757062	36	2
77	7.0000	400.00	420.84	2800.00	321.87	2478.13	20baac49-a9bd-4318-a431-128b28ac8dc7	2026-11-30 04:42:35.757062	37	2
78	7.0000	400.00	420.28	2800.00	321.76	2478.24	89250b71-470d-451b-8c12-c85dec2a6c2a	2026-11-30 04:42:35.757062	38	2
79	7.0000	400.00	419.72	2800.00	321.66	2478.34	d8e2311d-3515-473f-8331-d995e68006f4	2026-11-30 04:42:35.757062	39	2
80	7.0000	400.00	422.48	2800.00	322.19	2477.81	51244665-59ba-467e-aa8c-8516f7bd6092	2026-11-30 04:42:35.757062	40	2
\.


ALTER TABLE public.recibo ENABLE TRIGGER ALL;

--
-- Data for Name: desglose; Type: TABLE DATA; Schema: public; Owner: -
--

ALTER TABLE public.desglose DISABLE TRIGGER ALL;

COPY public.desglose (id_recibo, clave_concepto, importe, importe_exento, detalle, id_descuento) FROM stdin;
1	SUELDO	8400.00	0.00	1200.00 × 7.0000 días = 8400.00	\N
1	ISR	1364.98	0.00	base gravada 8400.00; tarifa: 1304.48 + (8400.00 - 8142.76) × 23.52% = 1364.98; menos subsidio 0	\N
1	IMSS	236.65	0.00	SBC = 1200.00 × 1.0575 = 1269.00; 7 días asegurados, 7 trabajados; excedente 3 UMA 25.68 + dinero 22.21 + pensionados 33.31 + invalidez 55.52 + cesantía 99.93 = 236.65	\N
2	SUELDO	3360.00	0.00	480.00 × 7.0000 días = 3360.00	\N
2	ISR	306.41	0.00	base gravada 3360.00; tarifa: 232.95 + (3360.00 - 2900.86) × 16.00% = 306.41; menos subsidio 0	\N
2	IMSS	88.62	0.00	SBC = 480.00 × 1.0562 = 506.98; 7 días asegurados, 7 trabajados; excedente 3 UMA 4.34 + dinero 8.87 + pensionados 13.31 + invalidez 22.18 + cesantía 39.92 = 88.62	\N
3	SUELDO	3360.00	0.00	480.00 × 7.0000 días = 3360.00	\N
3	ISR	306.41	0.00	base gravada 3360.00; tarifa: 232.95 + (3360.00 - 2900.86) × 16.00% = 306.41; menos subsidio 0	\N
3	IMSS	88.49	0.00	SBC = 480.00 × 1.0548 = 506.30; 7 días asegurados, 7 trabajados; excedente 3 UMA 4.32 + dinero 8.86 + pensionados 13.29 + invalidez 22.15 + cesantía 39.87 = 88.49	\N
4	SUELDO	4340.00	0.00	620.00 × 7.0000 días = 4340.00	\N
4	ISR	492.21	0.00	base gravada 4340.00; tarifa: 427.56 + (4340.00 - 4037.35) × 21.36% = 492.21; menos subsidio 0	\N
4	IMSS	117.00	0.00	SBC = 620.00 × 1.0534 = 653.11; 7 días asegurados, 7 trabajados; excedente 3 UMA 8.43 + dinero 11.43 + pensionados 17.14 + invalidez 28.57 + cesantía 51.43 = 117.00	\N
4	CUOTA_SINDICAL	43.40	0.00	1% de sueldo 4340.00	\N
5	SUELDO	4340.00	0.00	620.00 × 7.0000 días = 4340.00	\N
5	ISR	492.21	0.00	base gravada 4340.00; tarifa: 427.56 + (4340.00 - 4037.35) × 21.36% = 492.21; menos subsidio 0	\N
5	IMSS	116.86	0.00	SBC = 620.00 × 1.0521 = 652.30; 7 días asegurados, 7 trabajados; excedente 3 UMA 8.41 + dinero 11.42 + pensionados 17.12 + invalidez 28.54 + cesantía 51.37 = 116.86	\N
5	CUOTA_SINDICAL	43.40	0.00	1% de sueldo 4340.00	\N
6	SUELDO	4340.00	0.00	620.00 × 7.0000 días = 4340.00	\N
6	ISR	492.21	0.00	base gravada 4340.00; tarifa: 427.56 + (4340.00 - 4037.35) × 21.36% = 492.21; menos subsidio 0	\N
6	IMSS	116.69	0.00	SBC = 620.00 × 1.0507 = 651.43; 7 días asegurados, 7 trabajados; excedente 3 UMA 8.39 + dinero 11.40 + pensionados 17.10 + invalidez 28.50 + cesantía 51.30 = 116.69	\N
6	CUOTA_SINDICAL	43.40	0.00	1% de sueldo 4340.00	\N
6	INFONAVIT	185.40	0.00	185.40 por semana	1
7	SUELDO	3150.00	0.00	450.00 × 7.0000 días = 3150.00	\N
7	ISR	272.81	0.00	base gravada 3150.00; tarifa: 232.95 + (3150.00 - 2900.86) × 16.00% = 272.81; menos subsidio 0	\N
7	IMSS	81.86	0.00	SBC = 450.00 × 1.0493 = 472.19; 7 días asegurados, 7 trabajados; excedente 3 UMA 3.37 + dinero 8.26 + pensionados 12.39 + invalidez 20.66 + cesantía 37.18 = 81.86	\N
7	CUOTA_SINDICAL	31.50	0.00	1% de sueldo 3150.00	\N
8	SUELDO	2624.99	0.00	450.00 × 5.8333 días = 2624.99 (7 - (1.00 falta(s) + 0 de incapacidad) × 7/6)	\N
8	ISR	79.60	0.00	base gravada 2624.99; tarifa: 96.93 + (2624.99 - 1650.65) × 10.88% = 202.94; menos subsidio 123.34	\N
8	IMSS	74.15	0.00	SBC = 450.00 × 1.0562 = 475.29; 7 días asegurados, 6.00 trabajados; excedente 3 UMA 3.45 + dinero 8.32 + pensionados 12.48 + invalidez 17.82 + cesantía 32.08 = 74.15	\N
8	CUOTA_SINDICAL	26.25	0.00	1% de sueldo 2624.99	\N
9	SUELDO	3150.00	0.00	450.00 × 7.0000 días = 3150.00	\N
9	HORAS_EXTRA_DOBLES	675.00	337.50	6.00 h × (450.00 / 8) × 2 = 675.00; exento 50 % hasta 5 UMA (586.55)	\N
9	ISR	329.03	0.00	base gravada 3487.50; tarifa: 308.35 + (3487.50 - 3372.12) × 17.92% = 329.03; menos subsidio 0	\N
9	IMSS	82.47	0.00	SBC = 450.00 × 1.0562 = 475.29; 7 días asegurados, 7 trabajados; excedente 3 UMA 3.45 + dinero 8.32 + pensionados 12.48 + invalidez 20.79 + cesantía 37.43 = 82.47	\N
9	CUOTA_SINDICAL	31.50	0.00	1% de sueldo 3150.00	\N
10	SUELDO	3150.00	0.00	450.00 × 7.0000 días = 3150.00	\N
10	ISR	272.81	0.00	base gravada 3150.00; tarifa: 232.95 + (3150.00 - 2900.86) × 16.00% = 272.81; menos subsidio 0	\N
10	IMSS	82.47	0.00	SBC = 450.00 × 1.0562 = 475.29; 7 días asegurados, 7 trabajados; excedente 3 UMA 3.45 + dinero 8.32 + pensionados 12.48 + invalidez 20.79 + cesantía 37.43 = 82.47	\N
10	CUOTA_SINDICAL	31.50	0.00	1% de sueldo 3150.00	\N
11	SUELDO	3150.00	0.00	450.00 × 7.0000 días = 3150.00	\N
11	ISR	272.81	0.00	base gravada 3150.00; tarifa: 232.95 + (3150.00 - 2900.86) × 16.00% = 272.81; menos subsidio 0	\N
11	IMSS	82.36	0.00	SBC = 450.00 × 1.0548 = 474.66; 7 días asegurados, 7 trabajados; excedente 3 UMA 3.44 + dinero 8.31 + pensionados 12.46 + invalidez 20.77 + cesantía 37.38 = 82.36	\N
11	CUOTA_SINDICAL	31.50	0.00	1% de sueldo 3150.00	\N
11	PRESTAMO	150.00	0.00	150.00 por semana	3
12	SUELDO	3150.00	0.00	450.00 × 7.0000 días = 3150.00	\N
12	ISR	272.81	0.00	base gravada 3150.00; tarifa: 232.95 + (3150.00 - 2900.86) × 16.00% = 272.81; menos subsidio 0	\N
12	IMSS	82.23	0.00	SBC = 450.00 × 1.0534 = 474.03; 7 días asegurados, 7 trabajados; excedente 3 UMA 3.42 + dinero 8.30 + pensionados 12.44 + invalidez 20.74 + cesantía 37.33 = 82.23	\N
12	CUOTA_SINDICAL	31.50	0.00	1% de sueldo 3150.00	\N
13	SUELDO	3150.00	0.00	450.00 × 7.0000 días = 3150.00	\N
13	ISR	272.81	0.00	base gravada 3150.00; tarifa: 232.95 + (3150.00 - 2900.86) × 16.00% = 272.81; menos subsidio 0	\N
13	IMSS	82.11	0.00	SBC = 450.00 × 1.0521 = 473.45; 7 días asegurados, 7 trabajados; excedente 3 UMA 3.40 + dinero 8.29 + pensionados 12.43 + invalidez 20.71 + cesantía 37.28 = 82.11	\N
13	CUOTA_SINDICAL	31.50	0.00	1% de sueldo 3150.00	\N
13	FONACOT	120.00	0.00	120.00 por semana	2
14	SUELDO	3150.00	0.00	450.00 × 7.0000 días = 3150.00	\N
14	ISR	272.81	0.00	base gravada 3150.00; tarifa: 232.95 + (3150.00 - 2900.86) × 16.00% = 272.81; menos subsidio 0	\N
14	IMSS	81.98	0.00	SBC = 450.00 × 1.0507 = 472.82; 7 días asegurados, 7 trabajados; excedente 3 UMA 3.38 + dinero 8.27 + pensionados 12.41 + invalidez 20.69 + cesantía 37.23 = 81.98	\N
14	CUOTA_SINDICAL	31.50	0.00	1% de sueldo 3150.00	\N
15	SUELDO	3150.00	0.00	450.00 × 7.0000 días = 3150.00	\N
15	ISR	272.81	0.00	base gravada 3150.00; tarifa: 232.95 + (3150.00 - 2900.86) × 16.00% = 272.81; menos subsidio 0	\N
15	IMSS	81.86	0.00	SBC = 450.00 × 1.0493 = 472.19; 7 días asegurados, 7 trabajados; excedente 3 UMA 3.37 + dinero 8.26 + pensionados 12.39 + invalidez 20.66 + cesantía 37.18 = 81.86	\N
15	CUOTA_SINDICAL	31.50	0.00	1% de sueldo 3150.00	\N
16	SUELDO	3150.00	0.00	450.00 × 7.0000 días = 3150.00	\N
16	HORAS_EXTRA_DOBLES	337.50	168.75	3.00 h × (450.00 / 8) × 2 = 337.50; exento 50 % hasta 5 UMA (586.55)	\N
16	ISR	299.81	0.00	base gravada 3318.75; tarifa: 232.95 + (3318.75 - 2900.86) × 16.00% = 299.81; menos subsidio 0	\N
16	IMSS	82.47	0.00	SBC = 450.00 × 1.0562 = 475.29; 7 días asegurados, 7 trabajados; excedente 3 UMA 3.45 + dinero 8.32 + pensionados 12.48 + invalidez 20.79 + cesantía 37.43 = 82.47	\N
16	CUOTA_SINDICAL	31.50	0.00	1% de sueldo 3150.00	\N
17	SUELDO	2205.28	0.00	315.04 × 7.0000 días = 2205.28	\N
18	SUELDO	2205.28	0.00	315.04 × 7.0000 días = 2205.28	\N
19	SUELDO	2205.28	0.00	315.04 × 7.0000 días = 2205.28	\N
20	SUELDO	2205.28	0.00	315.04 × 7.0000 días = 2205.28	\N
21	SUELDO	2205.28	0.00	315.04 × 7.0000 días = 2205.28	\N
22	SUELDO	2205.28	0.00	315.04 × 7.0000 días = 2205.28	\N
23	SUELDO	1260.00	0.00	360.00 × 3.5000 días = 1260.00 (7 - (0 falta(s) + 3.00 de incapacidad) × 7/6)	\N
23	IMSS	36.30	0.00	SBC = 360.00 × 1.0493 = 377.75; 4.00 días asegurados, 4.00 trabajados; excedente 3 UMA 0.41 + dinero 3.78 + pensionados 5.67 + invalidez 9.44 + cesantía 17.00 = 36.30	\N
24	SUELDO	2520.00	0.00	360.00 × 7.0000 días = 2520.00	\N
24	ISR	68.18	0.00	base gravada 2520.00; tarifa: 96.93 + (2520.00 - 1650.65) × 10.88% = 191.52; menos subsidio 123.34	\N
24	IMSS	64.00	0.00	SBC = 360.00 × 1.0562 = 380.23; 7 días asegurados, 7 trabajados; excedente 3 UMA 0.79 + dinero 6.65 + pensionados 9.98 + invalidez 16.64 + cesantía 29.94 = 64.00	\N
25	SUELDO	2520.00	0.00	360.00 × 7.0000 días = 2520.00	\N
25	ISR	68.18	0.00	base gravada 2520.00; tarifa: 96.93 + (2520.00 - 1650.65) × 10.88% = 191.52; menos subsidio 123.34	\N
25	IMSS	64.00	0.00	SBC = 360.00 × 1.0562 = 380.23; 7 días asegurados, 7 trabajados; excedente 3 UMA 0.79 + dinero 6.65 + pensionados 9.98 + invalidez 16.64 + cesantía 29.94 = 64.00	\N
26	SUELDO	2520.00	0.00	360.00 × 7.0000 días = 2520.00	\N
26	ISR	68.18	0.00	base gravada 2520.00; tarifa: 96.93 + (2520.00 - 1650.65) × 10.88% = 191.52; menos subsidio 123.34	\N
26	IMSS	63.91	0.00	SBC = 360.00 × 1.0548 = 379.73; 7 días asegurados, 7 trabajados; excedente 3 UMA 0.78 + dinero 6.65 + pensionados 9.97 + invalidez 16.61 + cesantía 29.90 = 63.91	\N
27	SUELDO	2520.00	0.00	360.00 × 7.0000 días = 2520.00	\N
27	ISR	68.18	0.00	base gravada 2520.00; tarifa: 96.93 + (2520.00 - 1650.65) × 10.88% = 191.52; menos subsidio 123.34	\N
27	IMSS	63.91	0.00	SBC = 360.00 × 1.0548 = 379.73; 7 días asegurados, 7 trabajados; excedente 3 UMA 0.78 + dinero 6.65 + pensionados 9.97 + invalidez 16.61 + cesantía 29.90 = 63.91	\N
28	SUELDO	2520.00	0.00	360.00 × 7.0000 días = 2520.00	\N
28	ISR	68.18	0.00	base gravada 2520.00; tarifa: 96.93 + (2520.00 - 1650.65) × 10.88% = 191.52; menos subsidio 123.34	\N
28	IMSS	63.80	0.00	SBC = 360.00 × 1.0534 = 379.22; 7 días asegurados, 7 trabajados; excedente 3 UMA 0.76 + dinero 6.64 + pensionados 9.95 + invalidez 16.59 + cesantía 29.86 = 63.80	\N
29	SUELDO	2520.00	0.00	360.00 × 7.0000 días = 2520.00	\N
29	ISR	68.18	0.00	base gravada 2520.00; tarifa: 96.93 + (2520.00 - 1650.65) × 10.88% = 191.52; menos subsidio 123.34	\N
29	IMSS	63.72	0.00	SBC = 360.00 × 1.0521 = 378.76; 7 días asegurados, 7 trabajados; excedente 3 UMA 0.75 + dinero 6.63 + pensionados 9.94 + invalidez 16.57 + cesantía 29.83 = 63.72	\N
30	SUELDO	2520.00	0.00	360.00 × 7.0000 días = 2520.00	\N
30	ISR	68.18	0.00	base gravada 2520.00; tarifa: 96.93 + (2520.00 - 1650.65) × 10.88% = 191.52; menos subsidio 123.34	\N
30	IMSS	63.63	0.00	SBC = 360.00 × 1.0507 = 378.25; 7 días asegurados, 7 trabajados; excedente 3 UMA 0.74 + dinero 6.62 + pensionados 9.93 + invalidez 16.55 + cesantía 29.79 = 63.63	\N
31	SUELDO	2730.00	0.00	390.00 × 7.0000 días = 2730.00	\N
31	ISR	214.36	0.00	base gravada 2730.00; tarifa: 96.93 + (2730.00 - 1650.65) × 10.88% = 214.36; menos subsidio 0	\N
31	IMSS	69.63	0.00	SBC = 390.00 × 1.0493 = 409.23; 7 días asegurados, 7 trabajados; excedente 3 UMA 1.60 + dinero 7.16 + pensionados 10.74 + invalidez 17.90 + cesantía 32.23 = 69.63	\N
32	SUELDO	2730.00	0.00	390.00 × 7.0000 días = 2730.00	\N
32	ISR	214.36	0.00	base gravada 2730.00; tarifa: 96.93 + (2730.00 - 1650.65) × 10.88% = 214.36; menos subsidio 0	\N
32	IMSS	70.16	0.00	SBC = 390.00 × 1.0562 = 411.92; 7 días asegurados, 7 trabajados; excedente 3 UMA 1.68 + dinero 7.21 + pensionados 10.81 + invalidez 18.02 + cesantía 32.44 = 70.16	\N
33	SUELDO	2730.00	0.00	390.00 × 7.0000 días = 2730.00	\N
33	ISR	214.36	0.00	base gravada 2730.00; tarifa: 96.93 + (2730.00 - 1650.65) × 10.88% = 214.36; menos subsidio 0	\N
33	IMSS	70.16	0.00	SBC = 390.00 × 1.0562 = 411.92; 7 días asegurados, 7 trabajados; excedente 3 UMA 1.68 + dinero 7.21 + pensionados 10.81 + invalidez 18.02 + cesantía 32.44 = 70.16	\N
34	SUELDO	2730.00	0.00	390.00 × 7.0000 días = 2730.00	\N
34	ISR	214.36	0.00	base gravada 2730.00; tarifa: 96.93 + (2730.00 - 1650.65) × 10.88% = 214.36; menos subsidio 0	\N
34	IMSS	70.16	0.00	SBC = 390.00 × 1.0562 = 411.92; 7 días asegurados, 7 trabajados; excedente 3 UMA 1.68 + dinero 7.21 + pensionados 10.81 + invalidez 18.02 + cesantía 32.44 = 70.16	\N
35	SUELDO	2800.00	0.00	400.00 × 7.0000 días = 2800.00	\N
35	ISR	221.98	0.00	base gravada 2800.00; tarifa: 96.93 + (2800.00 - 1650.65) × 10.88% = 221.98; menos subsidio 0	\N
35	IMSS	72.11	0.00	SBC = 400.00 × 1.0548 = 421.92; 7 días asegurados, 7 trabajados; excedente 3 UMA 1.96 + dinero 7.38 + pensionados 11.08 + invalidez 18.46 + cesantía 33.23 = 72.11	\N
35	CUOTA_SINDICAL	28.00	0.00	1% de sueldo 2800.00	\N
36	SUELDO	2800.00	0.00	400.00 × 7.0000 días = 2800.00	\N
36	ISR	221.98	0.00	base gravada 2800.00; tarifa: 96.93 + (2800.00 - 1650.65) × 10.88% = 221.98; menos subsidio 0	\N
36	IMSS	71.98	0.00	SBC = 400.00 × 1.0534 = 421.36; 7 días asegurados, 7 trabajados; excedente 3 UMA 1.94 + dinero 7.37 + pensionados 11.06 + invalidez 18.43 + cesantía 33.18 = 71.98	\N
36	CUOTA_SINDICAL	28.00	0.00	1% de sueldo 2800.00	\N
37	SUELDO	2800.00	0.00	400.00 × 7.0000 días = 2800.00	\N
37	ISR	221.98	0.00	base gravada 2800.00; tarifa: 96.93 + (2800.00 - 1650.65) × 10.88% = 221.98; menos subsidio 0	\N
37	IMSS	71.89	0.00	SBC = 400.00 × 1.0521 = 420.84; 7 días asegurados, 7 trabajados; excedente 3 UMA 1.93 + dinero 7.36 + pensionados 11.05 + invalidez 18.41 + cesantía 33.14 = 71.89	\N
37	CUOTA_SINDICAL	28.00	0.00	1% de sueldo 2800.00	\N
38	SUELDO	2800.00	0.00	400.00 × 7.0000 días = 2800.00	\N
38	ISR	221.98	0.00	base gravada 2800.00; tarifa: 96.93 + (2800.00 - 1650.65) × 10.88% = 221.98; menos subsidio 0	\N
38	IMSS	71.78	0.00	SBC = 400.00 × 1.0507 = 420.28; 7 días asegurados, 7 trabajados; excedente 3 UMA 1.91 + dinero 7.35 + pensionados 11.03 + invalidez 18.39 + cesantía 33.10 = 71.78	\N
38	CUOTA_SINDICAL	28.00	0.00	1% de sueldo 2800.00	\N
39	SUELDO	2800.00	0.00	400.00 × 7.0000 días = 2800.00	\N
39	ISR	221.98	0.00	base gravada 2800.00; tarifa: 96.93 + (2800.00 - 1650.65) × 10.88% = 221.98; menos subsidio 0	\N
39	IMSS	71.68	0.00	SBC = 400.00 × 1.0493 = 419.72; 7 días asegurados, 7 trabajados; excedente 3 UMA 1.90 + dinero 7.35 + pensionados 11.02 + invalidez 18.36 + cesantía 33.05 = 71.68	\N
39	CUOTA_SINDICAL	28.00	0.00	1% de sueldo 2800.00	\N
40	SUELDO	2800.00	0.00	400.00 × 7.0000 días = 2800.00	\N
40	ISR	221.98	0.00	base gravada 2800.00; tarifa: 96.93 + (2800.00 - 1650.65) × 10.88% = 221.98; menos subsidio 0	\N
40	IMSS	72.21	0.00	SBC = 400.00 × 1.0562 = 422.48; 7 días asegurados, 7 trabajados; excedente 3 UMA 1.98 + dinero 7.39 + pensionados 11.09 + invalidez 18.48 + cesantía 33.27 = 72.21	\N
40	CUOTA_SINDICAL	28.00	0.00	1% de sueldo 2800.00	\N
41	SUELDO	8400.00	0.00	1200.00 × 7.0000 días = 8400.00	\N
41	ISR	1364.98	0.00	base gravada 8400.00; tarifa: 1304.48 + (8400.00 - 8142.76) × 23.52% = 1364.98; menos subsidio 0	\N
41	IMSS	236.65	0.00	SBC = 1200.00 × 1.0575 = 1269.00; 7 días asegurados, 7 trabajados; excedente 3 UMA 25.68 + dinero 22.21 + pensionados 33.31 + invalidez 55.52 + cesantía 99.93 = 236.65	\N
42	SUELDO	3360.00	0.00	480.00 × 7.0000 días = 3360.00	\N
42	ISR	306.41	0.00	base gravada 3360.00; tarifa: 232.95 + (3360.00 - 2900.86) × 16.00% = 306.41; menos subsidio 0	\N
42	IMSS	88.62	0.00	SBC = 480.00 × 1.0562 = 506.98; 7 días asegurados, 7 trabajados; excedente 3 UMA 4.34 + dinero 8.87 + pensionados 13.31 + invalidez 22.18 + cesantía 39.92 = 88.62	\N
43	SUELDO	3360.00	0.00	480.00 × 7.0000 días = 3360.00	\N
43	ISR	306.41	0.00	base gravada 3360.00; tarifa: 232.95 + (3360.00 - 2900.86) × 16.00% = 306.41; menos subsidio 0	\N
43	IMSS	88.49	0.00	SBC = 480.00 × 1.0548 = 506.30; 7 días asegurados, 7 trabajados; excedente 3 UMA 4.32 + dinero 8.86 + pensionados 13.29 + invalidez 22.15 + cesantía 39.87 = 88.49	\N
44	SUELDO	4340.00	0.00	620.00 × 7.0000 días = 4340.00	\N
44	ISR	492.21	0.00	base gravada 4340.00; tarifa: 427.56 + (4340.00 - 4037.35) × 21.36% = 492.21; menos subsidio 0	\N
44	IMSS	117.00	0.00	SBC = 620.00 × 1.0534 = 653.11; 7 días asegurados, 7 trabajados; excedente 3 UMA 8.43 + dinero 11.43 + pensionados 17.14 + invalidez 28.57 + cesantía 51.43 = 117.00	\N
44	CUOTA_SINDICAL	43.40	0.00	1% de sueldo 4340.00	\N
45	SUELDO	4340.00	0.00	620.00 × 7.0000 días = 4340.00	\N
45	ISR	492.21	0.00	base gravada 4340.00; tarifa: 427.56 + (4340.00 - 4037.35) × 21.36% = 492.21; menos subsidio 0	\N
45	IMSS	116.86	0.00	SBC = 620.00 × 1.0521 = 652.30; 7 días asegurados, 7 trabajados; excedente 3 UMA 8.41 + dinero 11.42 + pensionados 17.12 + invalidez 28.54 + cesantía 51.37 = 116.86	\N
45	CUOTA_SINDICAL	43.40	0.00	1% de sueldo 4340.00	\N
46	SUELDO	4340.00	0.00	620.00 × 7.0000 días = 4340.00	\N
46	ISR	492.21	0.00	base gravada 4340.00; tarifa: 427.56 + (4340.00 - 4037.35) × 21.36% = 492.21; menos subsidio 0	\N
46	IMSS	116.69	0.00	SBC = 620.00 × 1.0507 = 651.43; 7 días asegurados, 7 trabajados; excedente 3 UMA 8.39 + dinero 11.40 + pensionados 17.10 + invalidez 28.50 + cesantía 51.30 = 116.69	\N
46	CUOTA_SINDICAL	43.40	0.00	1% de sueldo 4340.00	\N
46	INFONAVIT	185.40	0.00	185.40 por semana	1
47	SUELDO	3150.00	0.00	450.00 × 7.0000 días = 3150.00	\N
47	ISR	272.81	0.00	base gravada 3150.00; tarifa: 232.95 + (3150.00 - 2900.86) × 16.00% = 272.81; menos subsidio 0	\N
47	IMSS	81.86	0.00	SBC = 450.00 × 1.0493 = 472.19; 7 días asegurados, 7 trabajados; excedente 3 UMA 3.37 + dinero 8.26 + pensionados 12.39 + invalidez 20.66 + cesantía 37.18 = 81.86	\N
47	CUOTA_SINDICAL	31.50	0.00	1% de sueldo 3150.00	\N
48	SUELDO	2624.99	0.00	450.00 × 5.8333 días = 2624.99 (7 - (1.00 falta(s) + 0 de incapacidad) × 7/6)	\N
48	ISR	79.60	0.00	base gravada 2624.99; tarifa: 96.93 + (2624.99 - 1650.65) × 10.88% = 202.94; menos subsidio 123.34	\N
48	IMSS	74.15	0.00	SBC = 450.00 × 1.0562 = 475.29; 7 días asegurados, 6.00 trabajados; excedente 3 UMA 3.45 + dinero 8.32 + pensionados 12.48 + invalidez 17.82 + cesantía 32.08 = 74.15	\N
48	CUOTA_SINDICAL	26.25	0.00	1% de sueldo 2624.99	\N
49	SUELDO	3150.00	0.00	450.00 × 7.0000 días = 3150.00	\N
49	HORAS_EXTRA_DOBLES	1012.50	506.25	9 h × (450.00 / 8) × 2 = 1012.50; exento 50 % hasta 5 UMA (586.55)	\N
49	HORAS_EXTRA_TRIPLES	168.75	0.00	1.00 h × (450.00 / 8) × 3 = 168.75; pasan de 9 a la semana: pagan impuesto completo	\N
49	ISR	389.51	0.00	base gravada 3825.00; tarifa: 308.35 + (3825.00 - 3372.12) × 17.92% = 389.51; menos subsidio 0	\N
49	IMSS	82.47	0.00	SBC = 450.00 × 1.0562 = 475.29; 7 días asegurados, 7 trabajados; excedente 3 UMA 3.45 + dinero 8.32 + pensionados 12.48 + invalidez 20.79 + cesantía 37.43 = 82.47	\N
49	CUOTA_SINDICAL	31.50	0.00	1% de sueldo 3150.00	\N
50	SUELDO	3150.00	0.00	450.00 × 7.0000 días = 3150.00	\N
50	ISR	272.81	0.00	base gravada 3150.00; tarifa: 232.95 + (3150.00 - 2900.86) × 16.00% = 272.81; menos subsidio 0	\N
50	IMSS	82.47	0.00	SBC = 450.00 × 1.0562 = 475.29; 7 días asegurados, 7 trabajados; excedente 3 UMA 3.45 + dinero 8.32 + pensionados 12.48 + invalidez 20.79 + cesantía 37.43 = 82.47	\N
50	CUOTA_SINDICAL	31.50	0.00	1% de sueldo 3150.00	\N
51	SUELDO	3150.00	0.00	450.00 × 7.0000 días = 3150.00	\N
51	ISR	272.81	0.00	base gravada 3150.00; tarifa: 232.95 + (3150.00 - 2900.86) × 16.00% = 272.81; menos subsidio 0	\N
51	IMSS	82.36	0.00	SBC = 450.00 × 1.0548 = 474.66; 7 días asegurados, 7 trabajados; excedente 3 UMA 3.44 + dinero 8.31 + pensionados 12.46 + invalidez 20.77 + cesantía 37.38 = 82.36	\N
51	CUOTA_SINDICAL	31.50	0.00	1% de sueldo 3150.00	\N
51	PRESTAMO	150.00	0.00	150.00 por semana	3
52	SUELDO	3150.00	0.00	450.00 × 7.0000 días = 3150.00	\N
52	ISR	272.81	0.00	base gravada 3150.00; tarifa: 232.95 + (3150.00 - 2900.86) × 16.00% = 272.81; menos subsidio 0	\N
52	IMSS	82.23	0.00	SBC = 450.00 × 1.0534 = 474.03; 7 días asegurados, 7 trabajados; excedente 3 UMA 3.42 + dinero 8.30 + pensionados 12.44 + invalidez 20.74 + cesantía 37.33 = 82.23	\N
52	CUOTA_SINDICAL	31.50	0.00	1% de sueldo 3150.00	\N
53	SUELDO	3150.00	0.00	450.00 × 7.0000 días = 3150.00	\N
53	ISR	272.81	0.00	base gravada 3150.00; tarifa: 232.95 + (3150.00 - 2900.86) × 16.00% = 272.81; menos subsidio 0	\N
53	IMSS	82.11	0.00	SBC = 450.00 × 1.0521 = 473.45; 7 días asegurados, 7 trabajados; excedente 3 UMA 3.40 + dinero 8.29 + pensionados 12.43 + invalidez 20.71 + cesantía 37.28 = 82.11	\N
53	CUOTA_SINDICAL	31.50	0.00	1% de sueldo 3150.00	\N
53	FONACOT	120.00	0.00	120.00 por semana	2
54	SUELDO	3150.00	0.00	450.00 × 7.0000 días = 3150.00	\N
54	ISR	272.81	0.00	base gravada 3150.00; tarifa: 232.95 + (3150.00 - 2900.86) × 16.00% = 272.81; menos subsidio 0	\N
54	IMSS	81.98	0.00	SBC = 450.00 × 1.0507 = 472.82; 7 días asegurados, 7 trabajados; excedente 3 UMA 3.38 + dinero 8.27 + pensionados 12.41 + invalidez 20.69 + cesantía 37.23 = 81.98	\N
54	CUOTA_SINDICAL	31.50	0.00	1% de sueldo 3150.00	\N
55	SUELDO	3150.00	0.00	450.00 × 7.0000 días = 3150.00	\N
55	ISR	272.81	0.00	base gravada 3150.00; tarifa: 232.95 + (3150.00 - 2900.86) × 16.00% = 272.81; menos subsidio 0	\N
55	IMSS	81.86	0.00	SBC = 450.00 × 1.0493 = 472.19; 7 días asegurados, 7 trabajados; excedente 3 UMA 3.37 + dinero 8.26 + pensionados 12.39 + invalidez 20.66 + cesantía 37.18 = 81.86	\N
55	CUOTA_SINDICAL	31.50	0.00	1% de sueldo 3150.00	\N
56	SUELDO	3150.00	0.00	450.00 × 7.0000 días = 3150.00	\N
56	HORAS_EXTRA_DOBLES	337.50	168.75	3.00 h × (450.00 / 8) × 2 = 337.50; exento 50 % hasta 5 UMA (586.55)	\N
56	ISR	299.81	0.00	base gravada 3318.75; tarifa: 232.95 + (3318.75 - 2900.86) × 16.00% = 299.81; menos subsidio 0	\N
56	IMSS	82.47	0.00	SBC = 450.00 × 1.0562 = 475.29; 7 días asegurados, 7 trabajados; excedente 3 UMA 3.45 + dinero 8.32 + pensionados 12.48 + invalidez 20.79 + cesantía 37.43 = 82.47	\N
56	CUOTA_SINDICAL	31.50	0.00	1% de sueldo 3150.00	\N
57	SUELDO	2205.28	0.00	315.04 × 7.0000 días = 2205.28	\N
58	SUELDO	2205.28	0.00	315.04 × 7.0000 días = 2205.28	\N
59	SUELDO	2205.28	0.00	315.04 × 7.0000 días = 2205.28	\N
60	SUELDO	2205.28	0.00	315.04 × 7.0000 días = 2205.28	\N
61	SUELDO	2205.28	0.00	315.04 × 7.0000 días = 2205.28	\N
62	SUELDO	2205.28	0.00	315.04 × 7.0000 días = 2205.28	\N
63	SUELDO	1260.00	0.00	360.00 × 3.5000 días = 1260.00 (7 - (0 falta(s) + 3.00 de incapacidad) × 7/6)	\N
63	IMSS	36.30	0.00	SBC = 360.00 × 1.0493 = 377.75; 4.00 días asegurados, 4.00 trabajados; excedente 3 UMA 0.41 + dinero 3.78 + pensionados 5.67 + invalidez 9.44 + cesantía 17.00 = 36.30	\N
64	SUELDO	2520.00	0.00	360.00 × 7.0000 días = 2520.00	\N
64	ISR	68.18	0.00	base gravada 2520.00; tarifa: 96.93 + (2520.00 - 1650.65) × 10.88% = 191.52; menos subsidio 123.34	\N
64	IMSS	64.00	0.00	SBC = 360.00 × 1.0562 = 380.23; 7 días asegurados, 7 trabajados; excedente 3 UMA 0.79 + dinero 6.65 + pensionados 9.98 + invalidez 16.64 + cesantía 29.94 = 64.00	\N
65	SUELDO	2520.00	0.00	360.00 × 7.0000 días = 2520.00	\N
65	ISR	68.18	0.00	base gravada 2520.00; tarifa: 96.93 + (2520.00 - 1650.65) × 10.88% = 191.52; menos subsidio 123.34	\N
65	IMSS	64.00	0.00	SBC = 360.00 × 1.0562 = 380.23; 7 días asegurados, 7 trabajados; excedente 3 UMA 0.79 + dinero 6.65 + pensionados 9.98 + invalidez 16.64 + cesantía 29.94 = 64.00	\N
66	SUELDO	2520.00	0.00	360.00 × 7.0000 días = 2520.00	\N
66	ISR	68.18	0.00	base gravada 2520.00; tarifa: 96.93 + (2520.00 - 1650.65) × 10.88% = 191.52; menos subsidio 123.34	\N
66	IMSS	63.91	0.00	SBC = 360.00 × 1.0548 = 379.73; 7 días asegurados, 7 trabajados; excedente 3 UMA 0.78 + dinero 6.65 + pensionados 9.97 + invalidez 16.61 + cesantía 29.90 = 63.91	\N
67	SUELDO	2520.00	0.00	360.00 × 7.0000 días = 2520.00	\N
67	ISR	68.18	0.00	base gravada 2520.00; tarifa: 96.93 + (2520.00 - 1650.65) × 10.88% = 191.52; menos subsidio 123.34	\N
67	IMSS	63.91	0.00	SBC = 360.00 × 1.0548 = 379.73; 7 días asegurados, 7 trabajados; excedente 3 UMA 0.78 + dinero 6.65 + pensionados 9.97 + invalidez 16.61 + cesantía 29.90 = 63.91	\N
68	SUELDO	2520.00	0.00	360.00 × 7.0000 días = 2520.00	\N
68	ISR	68.18	0.00	base gravada 2520.00; tarifa: 96.93 + (2520.00 - 1650.65) × 10.88% = 191.52; menos subsidio 123.34	\N
68	IMSS	63.80	0.00	SBC = 360.00 × 1.0534 = 379.22; 7 días asegurados, 7 trabajados; excedente 3 UMA 0.76 + dinero 6.64 + pensionados 9.95 + invalidez 16.59 + cesantía 29.86 = 63.80	\N
69	SUELDO	2520.00	0.00	360.00 × 7.0000 días = 2520.00	\N
69	ISR	68.18	0.00	base gravada 2520.00; tarifa: 96.93 + (2520.00 - 1650.65) × 10.88% = 191.52; menos subsidio 123.34	\N
69	IMSS	63.72	0.00	SBC = 360.00 × 1.0521 = 378.76; 7 días asegurados, 7 trabajados; excedente 3 UMA 0.75 + dinero 6.63 + pensionados 9.94 + invalidez 16.57 + cesantía 29.83 = 63.72	\N
70	SUELDO	2520.00	0.00	360.00 × 7.0000 días = 2520.00	\N
70	ISR	68.18	0.00	base gravada 2520.00; tarifa: 96.93 + (2520.00 - 1650.65) × 10.88% = 191.52; menos subsidio 123.34	\N
70	IMSS	63.63	0.00	SBC = 360.00 × 1.0507 = 378.25; 7 días asegurados, 7 trabajados; excedente 3 UMA 0.74 + dinero 6.62 + pensionados 9.93 + invalidez 16.55 + cesantía 29.79 = 63.63	\N
71	SUELDO	2730.00	0.00	390.00 × 7.0000 días = 2730.00	\N
71	ISR	214.36	0.00	base gravada 2730.00; tarifa: 96.93 + (2730.00 - 1650.65) × 10.88% = 214.36; menos subsidio 0	\N
71	IMSS	69.63	0.00	SBC = 390.00 × 1.0493 = 409.23; 7 días asegurados, 7 trabajados; excedente 3 UMA 1.60 + dinero 7.16 + pensionados 10.74 + invalidez 17.90 + cesantía 32.23 = 69.63	\N
72	SUELDO	2730.00	0.00	390.00 × 7.0000 días = 2730.00	\N
72	ISR	214.36	0.00	base gravada 2730.00; tarifa: 96.93 + (2730.00 - 1650.65) × 10.88% = 214.36; menos subsidio 0	\N
72	IMSS	70.16	0.00	SBC = 390.00 × 1.0562 = 411.92; 7 días asegurados, 7 trabajados; excedente 3 UMA 1.68 + dinero 7.21 + pensionados 10.81 + invalidez 18.02 + cesantía 32.44 = 70.16	\N
73	SUELDO	2730.00	0.00	390.00 × 7.0000 días = 2730.00	\N
73	ISR	214.36	0.00	base gravada 2730.00; tarifa: 96.93 + (2730.00 - 1650.65) × 10.88% = 214.36; menos subsidio 0	\N
73	IMSS	70.16	0.00	SBC = 390.00 × 1.0562 = 411.92; 7 días asegurados, 7 trabajados; excedente 3 UMA 1.68 + dinero 7.21 + pensionados 10.81 + invalidez 18.02 + cesantía 32.44 = 70.16	\N
74	SUELDO	2730.00	0.00	390.00 × 7.0000 días = 2730.00	\N
74	ISR	214.36	0.00	base gravada 2730.00; tarifa: 96.93 + (2730.00 - 1650.65) × 10.88% = 214.36; menos subsidio 0	\N
74	IMSS	70.16	0.00	SBC = 390.00 × 1.0562 = 411.92; 7 días asegurados, 7 trabajados; excedente 3 UMA 1.68 + dinero 7.21 + pensionados 10.81 + invalidez 18.02 + cesantía 32.44 = 70.16	\N
75	SUELDO	2800.00	0.00	400.00 × 7.0000 días = 2800.00	\N
75	ISR	221.98	0.00	base gravada 2800.00; tarifa: 96.93 + (2800.00 - 1650.65) × 10.88% = 221.98; menos subsidio 0	\N
75	IMSS	72.11	0.00	SBC = 400.00 × 1.0548 = 421.92; 7 días asegurados, 7 trabajados; excedente 3 UMA 1.96 + dinero 7.38 + pensionados 11.08 + invalidez 18.46 + cesantía 33.23 = 72.11	\N
75	CUOTA_SINDICAL	28.00	0.00	1% de sueldo 2800.00	\N
76	SUELDO	2800.00	0.00	400.00 × 7.0000 días = 2800.00	\N
76	ISR	221.98	0.00	base gravada 2800.00; tarifa: 96.93 + (2800.00 - 1650.65) × 10.88% = 221.98; menos subsidio 0	\N
76	IMSS	71.98	0.00	SBC = 400.00 × 1.0534 = 421.36; 7 días asegurados, 7 trabajados; excedente 3 UMA 1.94 + dinero 7.37 + pensionados 11.06 + invalidez 18.43 + cesantía 33.18 = 71.98	\N
76	CUOTA_SINDICAL	28.00	0.00	1% de sueldo 2800.00	\N
77	SUELDO	2800.00	0.00	400.00 × 7.0000 días = 2800.00	\N
77	ISR	221.98	0.00	base gravada 2800.00; tarifa: 96.93 + (2800.00 - 1650.65) × 10.88% = 221.98; menos subsidio 0	\N
77	IMSS	71.89	0.00	SBC = 400.00 × 1.0521 = 420.84; 7 días asegurados, 7 trabajados; excedente 3 UMA 1.93 + dinero 7.36 + pensionados 11.05 + invalidez 18.41 + cesantía 33.14 = 71.89	\N
77	CUOTA_SINDICAL	28.00	0.00	1% de sueldo 2800.00	\N
78	SUELDO	2800.00	0.00	400.00 × 7.0000 días = 2800.00	\N
78	ISR	221.98	0.00	base gravada 2800.00; tarifa: 96.93 + (2800.00 - 1650.65) × 10.88% = 221.98; menos subsidio 0	\N
78	IMSS	71.78	0.00	SBC = 400.00 × 1.0507 = 420.28; 7 días asegurados, 7 trabajados; excedente 3 UMA 1.91 + dinero 7.35 + pensionados 11.03 + invalidez 18.39 + cesantía 33.10 = 71.78	\N
78	CUOTA_SINDICAL	28.00	0.00	1% de sueldo 2800.00	\N
79	SUELDO	2800.00	0.00	400.00 × 7.0000 días = 2800.00	\N
79	ISR	221.98	0.00	base gravada 2800.00; tarifa: 96.93 + (2800.00 - 1650.65) × 10.88% = 221.98; menos subsidio 0	\N
79	IMSS	71.68	0.00	SBC = 400.00 × 1.0493 = 419.72; 7 días asegurados, 7 trabajados; excedente 3 UMA 1.90 + dinero 7.35 + pensionados 11.02 + invalidez 18.36 + cesantía 33.05 = 71.68	\N
79	CUOTA_SINDICAL	28.00	0.00	1% de sueldo 2800.00	\N
80	SUELDO	2800.00	0.00	400.00 × 7.0000 días = 2800.00	\N
80	ISR	221.98	0.00	base gravada 2800.00; tarifa: 96.93 + (2800.00 - 1650.65) × 10.88% = 221.98; menos subsidio 0	\N
80	IMSS	72.21	0.00	SBC = 400.00 × 1.0562 = 422.48; 7 días asegurados, 7 trabajados; excedente 3 UMA 1.98 + dinero 7.39 + pensionados 11.09 + invalidez 18.48 + cesantía 33.27 = 72.21	\N
80	CUOTA_SINDICAL	28.00	0.00	1% de sueldo 2800.00	\N
\.


ALTER TABLE public.desglose ENABLE TRIGGER ALL;

--
-- Data for Name: incidencia; Type: TABLE DATA; Schema: public; Owner: -
--

ALTER TABLE public.incidencia DISABLE TRIGGER ALL;

COPY public.incidencia (id_incidencia, tipo, cantidad, estado, comentario, capturada_en, id_usuario_captura, id_usuario_revisa, id_empleado, id_periodo) FROM stdin;
1	FALTA	1.00	APROBADA	\N	2026-11-30 04:42:28.668946	4	2	8	1
2	HORAS_EXTRA	6.00	APROBADA	\N	2026-11-30 04:42:28.716811	4	2	9	1
3	HORAS_EXTRA	3.00	APROBADA	\N	2026-11-30 04:42:28.762651	4	2	16	1
4	INCAPACIDAD	3.00	APROBADA	\N	2026-11-30 04:42:28.80994	4	2	23	1
5	FALTA	1.00	APROBADA	\N	2026-11-30 04:42:34.8708	4	2	8	2
6	HORAS_EXTRA	10.00	APROBADA	\N	2026-11-30 04:42:34.923746	4	2	9	2
7	HORAS_EXTRA	3.00	APROBADA	\N	2026-11-30 04:42:34.970919	4	2	16	2
8	INCAPACIDAD	3.00	APROBADA	\N	2026-11-30 04:42:35.021071	4	2	23	2
9	FALTA	1.00	CAPTURADA	\N	2026-11-30 04:42:40.672723	4	\N	8	3
10	HORAS_EXTRA	14.00	CAPTURADA	\N	2026-11-30 04:42:40.718573	4	\N	9	3
11	HORAS_EXTRA	3.00	CAPTURADA	\N	2026-11-30 04:42:40.765707	4	\N	16	3
12	INCAPACIDAD	3.00	CAPTURADA	\N	2026-11-30 04:42:40.812872	4	\N	23	3
\.


ALTER TABLE public.incidencia ENABLE TRIGGER ALL;

--
-- Name: area_id_area_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.area_id_area_seq', 4, true);


--
-- Name: bitacora_id_bitacora_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.bitacora_id_bitacora_seq', 59, true);


--
-- Name: descuento_id_descuento_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.descuento_id_descuento_seq', 3, true);


--
-- Name: empleado_id_empleado_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.empleado_id_empleado_seq', 40, true);


--
-- Name: incidencia_id_incidencia_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.incidencia_id_incidencia_seq', 12, true);


--
-- Name: periodo_id_periodo_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.periodo_id_periodo_seq', 3, true);


--
-- Name: puesto_id_puesto_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.puesto_id_puesto_seq', 8, true);


--
-- Name: recibo_id_recibo_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.recibo_id_recibo_seq', 80, true);


--
-- Name: usuario_id_usuario_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.usuario_id_usuario_seq', 7, true);


--
-- PostgreSQL database dump complete
--

\unrestrict AuIQNBnl5M1MD48zBo7ecg7cFRFGHaCuNUlfGgzfCVj2H7EJXCZOv1XrU4nmFF4

