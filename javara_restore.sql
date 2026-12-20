--
-- PostgreSQL database dump
--

\restrict xRRWFDPYB4f23LolTSlOBkboLvjwYnWs4k90jJQElOQlBJ3jaVdU9SA7zkKaULw

-- Dumped from database version 18.3
-- Dumped by pg_dump version 18.3

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: ai_contents; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ai_contents (
    id bigint NOT NULL,
    event_id bigint,
    content_type character varying(40) NOT NULL,
    title character varying(180),
    content text NOT NULL,
    status character varying(30) DEFAULT 'draft'::character varying NOT NULL,
    created_by bigint,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: ai_contents_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.ai_contents_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: ai_contents_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.ai_contents_id_seq OWNED BY public.ai_contents.id;


--
-- Name: events; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.events (
    id bigint NOT NULL,
    name character varying(180) NOT NULL,
    description text,
    event_date timestamp with time zone NOT NULL,
    location character varying(180),
    capacity integer DEFAULT 0 NOT NULL,
    status character varying(30) DEFAULT 'draft'::character varying NOT NULL,
    created_by bigint,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT events_capacity_check CHECK ((capacity >= 0))
);


--
-- Name: events_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.events_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: events_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.events_id_seq OWNED BY public.events.id;


--
-- Name: participants; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.participants (
    id bigint NOT NULL,
    event_id bigint NOT NULL,
    full_name character varying(120) NOT NULL,
    email character varying(255) NOT NULL,
    attendance_status character varying(30) DEFAULT 'registered'::character varying NOT NULL,
    registered_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: participants_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.participants_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: participants_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.participants_id_seq OWNED BY public.participants.id;


--
-- Name: users; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.users (
    id bigint NOT NULL,
    full_name character varying(120) NOT NULL,
    email character varying(255) NOT NULL,
    password_hash text NOT NULL,
    role character varying(30) DEFAULT 'admin'::character varying NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.users_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: users_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.users_id_seq OWNED BY public.users.id;


--
-- Name: ai_contents id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_contents ALTER COLUMN id SET DEFAULT nextval('public.ai_contents_id_seq'::regclass);


--
-- Name: events id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.events ALTER COLUMN id SET DEFAULT nextval('public.events_id_seq'::regclass);


--
-- Name: participants id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.participants ALTER COLUMN id SET DEFAULT nextval('public.participants_id_seq'::regclass);


--
-- Name: users id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);


--
-- Data for Name: ai_contents; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.ai_contents (id, event_id, content_type, title, content, status, created_by, created_at, updated_at) FROM stdin;
1	\N	social_caption	bazzar 2026	Di Nusantara, ruang temu seperti pasar rakyat dan bazar selalu menyimpan makna yang melampaui transaksi jual beli. Ia adalah panggung kebersamaan tempat bertemunya hasil bumi, olahan pangan, kerajinan tangan, dan aneka kreasi lokal yang membawa cerita serta dedikasi para pembuatnya. Tradisi berkumpul ini merawat jalinan silaturahmi sekaligus menghidupkan denyut kebersamaan masyarakat.\n\nMenyambut momen istimewa di penghujung tahun, bazzar 2026 hadir menghadirkan pameran aneka produk mulai dari makanan, pakaian, hingga kerajinan pilihan. Sebuah wadah untuk saling menyapa, mengapresiasi karya, dan merayakan kebersamaan.\n\nMari berkunjung dan temukan pengalaman bermakna bersama kami.\n\nbazzar 2026\nKamis, 31 Desember 2026\nPukul 22:00\nLokasi: SLG kota kediri\n\nSampai jumpa.	draft	1	2026-12-17 15:36:33.733772+07	2026-12-17 15:36:33.733772+07
2	\N	social_caption	bazzar 2026	Menjelajahi ragam produk dan kreasi lokal selalu menghadirkan pengalaman yang berharga. Melalui bazzar 2026, mari nikmati suasana pameran yang mempertemukan aneka kebutuhan mulai dari kuliner, pakaian, hingga kerajinan tangan yang dihadirkan oleh komunitas dan pelaku usaha lokal.\n\nMari luangkan waktu untuk mengapresiasi karya lokal dan menemukan pengalaman berbelanja yang hangat di penghujung tahun.\n\nDetail Event:\nTanggal: 31 Desember 2026\nWaktu: 22.00\nLokasi: SLG kota kediri\n\nBergabunglah bersama kami dan temukan ragam pilihan menarik. Sampai jumpa di bazzar 2026!	draft	1	2026-12-17 15:41:36.518977+07	2026-12-17 15:41:36.518977+07
3	\N	social_caption	bazzar 2026	bazzar 2026\n\nMenghadirkan ruang temu dan pameran yang merangkum aneka ragam produk pilihan, mulai dari makanan, pakaian, kerajinan, hingga produk-produk lokal. Kegiatan ini menjadi wadah untuk merayakan keberagaman karya, potensi UMKM, dan interaksi hangat bersama komunitas.\n\nDetail Acara:\nHari, Tanggal: 31 Desember 2026\nWaktu: 22.00\nLokasi: SLG Kota Kediri\n\nMari berkunjung, menjelajahi ragam produk yang dihadirkan, dan mengapresiasi karya lokal bersama-sama. Sampai jumpa di bazzar 2026.	draft	1	2026-12-17 15:44:02.357525+07	2026-12-17 15:44:02.357525+07
4	\N	social_caption	mas fais dengan mas tama	perang burung	draft	1	2026-12-17 15:45:07.816314+07	2026-12-17 15:45:07.816314+07
5	\N	email	bazzar 2026	edw	review	1	2026-12-17 15:45:28.816317+07	2026-12-17 15:45:28.816317+07
\.


--
-- Data for Name: events; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.events (id, name, description, event_date, location, capacity, status, created_by, created_at, updated_at) FROM stdin;
5	Temu jomok		2027-01-01 06:03:00+07	ngawi	100	published	\N	2026-12-19 13:04:09.752692+07	2026-12-19 13:05:48.576004+07
\.


--
-- Data for Name: participants; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.participants (id, event_id, full_name, email, attendance_status, registered_at) FROM stdin;
8	5	ananda	lokas1@gmail.com	registered	2026-12-19 13:06:10.636+07
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.users (id, full_name, email, password_hash, role, created_at, updated_at) FROM stdin;
1	JAVARA Admin	admin@gmail.com	76876f31b84c66cddb6605fa3f289931:098e8c90ae2295e1e5c8c94678f36b894cc6e2004f7b7e0255acb82d03af370add3524f0ac54fe4821b7bf3434211f9487dc187567359406a72d1158009188b9	admin	2026-12-17 06:41:17.244841+07	2026-12-17 06:41:17.244841+07
3	Final Verification	verify-1797464521@example.com	6e8bc15928fe311087cb83091425692d:5b29a756854bffe8759a64588431d1b036a05ea6716e22bf864c3fb97c8b89d0566b9cecc26c0a616496f81ede7a619234802df18022f0ae413ce46e21e8e65b	admin	2026-12-17 06:42:02.383704+07	2026-12-17 06:42:02.383704+07
4	Final Verification 2	verify-1797464562@example.com	c8b26e879dac1196f8b753c121f4862e:5f0c673499fe390c9fa50aea4c077a6b57a8a111de303c6466182fd7bb9649ee99b988ebc545a4981e291450a6ed0e9584d1641abcbe37431f1778116ef714c0	admin	2026-12-17 06:42:42.607757+07	2026-12-17 06:42:42.607757+07
11	ananda	lokas1@gmail.com	842208abd2344d5909aaa53a2e80e5bf:cacd635861accd38dd953eab00d2dc7931a7631dcc5a0b22f8f5499cbd518e2280cf1e8c801e9e226dc6167769b638063041f97cd5d82a4f15de8d800682515a	user	2026-12-19 11:25:17.401104+07	2026-12-19 11:25:17.401104+07
\.


--
-- Name: ai_contents_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.ai_contents_id_seq', 6, true);


--
-- Name: events_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.events_id_seq', 5, true);


--
-- Name: participants_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.participants_id_seq', 8, true);


--
-- Name: users_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.users_id_seq', 11, true);


--
-- Name: ai_contents ai_contents_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_contents
    ADD CONSTRAINT ai_contents_pkey PRIMARY KEY (id);


--
-- Name: events events_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.events
    ADD CONSTRAINT events_pkey PRIMARY KEY (id);


--
-- Name: participants participants_event_id_email_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.participants
    ADD CONSTRAINT participants_event_id_email_key UNIQUE (event_id, email);


--
-- Name: participants participants_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.participants
    ADD CONSTRAINT participants_pkey PRIMARY KEY (id);


--
-- Name: users users_email_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_email_key UNIQUE (email);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: ai_contents_event_id_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_contents_event_id_idx ON public.ai_contents USING btree (event_id);


--
-- Name: events_event_date_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX events_event_date_idx ON public.events USING btree (event_date);


--
-- Name: participants_event_id_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX participants_event_id_idx ON public.participants USING btree (event_id);


--
-- Name: ai_contents ai_contents_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_contents
    ADD CONSTRAINT ai_contents_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.users(id) ON DELETE SET NULL;


--
-- Name: ai_contents ai_contents_event_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_contents
    ADD CONSTRAINT ai_contents_event_id_fkey FOREIGN KEY (event_id) REFERENCES public.events(id) ON DELETE SET NULL;


--
-- Name: events events_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.events
    ADD CONSTRAINT events_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.users(id) ON DELETE SET NULL;


--
-- Name: participants participants_event_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.participants
    ADD CONSTRAINT participants_event_id_fkey FOREIGN KEY (event_id) REFERENCES public.events(id) ON DELETE CASCADE;


--
-- PostgreSQL database dump complete
--

\unrestrict xRRWFDPYB4f23LolTSlOBkboLvjwYnWs4k90jJQElOQlBJ3jaVdU9SA7zkKaULw

