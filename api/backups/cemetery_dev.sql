--
-- PostgreSQL database dump
--

\restrict 3950eGfciID6yNtZyenWDCMDmj5jjbBoWtGvjcHVhhyhdBVG1tsjKJv8tnjqMFa

-- Dumped from database version 18.3 (Homebrew)
-- Dumped by pg_dump version 18.3 (Homebrew)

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

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: applications; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.applications (
    id integer NOT NULL,
    kind character varying(80) NOT NULL,
    status character varying(50) NOT NULL,
    applicant_full_name character varying(255) NOT NULL,
    applicant_phone character varying(50),
    applicant_address text,
    applicant_passport character varying(255),
    deceased_full_name character varying(255) NOT NULL,
    deceased_birth_date date,
    deceased_death_date date,
    burial_date date,
    requested_cemetery_id integer,
    requested_quarter_id integer,
    requested_burial_place_id integer,
    requested_burial_number character varying(100),
    responsible_person_full_name character varying(255),
    responsible_person_phone character varying(50),
    ritual_company character varying(255),
    notes text,
    source character varying(50) NOT NULL,
    registered_by_user_id integer NOT NULL,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone,
    owner_id integer NOT NULL
);


--
-- Name: applications_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.applications_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: applications_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.applications_id_seq OWNED BY public.applications.id;


--
-- Name: audit_log; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.audit_log (
    id integer NOT NULL,
    user_id integer,
    action character varying(100) NOT NULL,
    table_name character varying(100) NOT NULL,
    record_id integer,
    old_value text,
    new_value text,
    ip_address character varying(50),
    created_at timestamp with time zone DEFAULT now()
);


--
-- Name: audit_log_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.audit_log_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: audit_log_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.audit_log_id_seq OWNED BY public.audit_log.id;


--
-- Name: burial_places; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.burial_places (
    id integer NOT NULL,
    cemetery_id integer NOT NULL,
    quarter_id integer,
    place_number character varying(100) NOT NULL,
    place_type character varying(50) NOT NULL,
    status character varying(50) NOT NULL,
    width_m numeric(10,2),
    height_m numeric(10,2),
    area_sq_m numeric(10,2),
    x numeric(12,2),
    y numeric(12,2),
    width numeric(12,2),
    height numeric(12,2),
    rotation numeric(12,2),
    shape character varying(50) NOT NULL,
    notes text,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone,
    owner_id integer NOT NULL
);


--
-- Name: burial_places_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.burial_places_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: burial_places_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.burial_places_id_seq OWNED BY public.burial_places.id;


--
-- Name: burials; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.burials (
    id integer NOT NULL,
    quarter_id integer,
    cemetery_id integer NOT NULL,
    burial_place_id integer,
    burial_number character varying(100) NOT NULL,
    type character varying(50) NOT NULL,
    status character varying(50) NOT NULL,
    deceased_full_name character varying(255) NOT NULL,
    deceased_birth_date date,
    deceased_death_date date,
    burial_date date,
    responsible_person_full_name character varying(255),
    responsible_person_phone character varying(50),
    funeral_company character varying(255),
    notes text,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone,
    owner_id integer NOT NULL
);


--
-- Name: burials_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.burials_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: burials_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.burials_id_seq OWNED BY public.burials.id;


--
-- Name: cemeteries; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.cemeteries (
    id integer NOT NULL,
    name character varying(200) NOT NULL,
    status character varying(50) NOT NULL,
    area numeric(10,2),
    has_quarters boolean,
    address text,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone,
    owner_id integer NOT NULL
);


--
-- Name: cemeteries_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.cemeteries_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: cemeteries_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.cemeteries_id_seq OWNED BY public.cemeteries.id;


--
-- Name: documents; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.documents (
    id integer NOT NULL,
    burial_id integer NOT NULL,
    document_type character varying(100) NOT NULL,
    file_path character varying(500) NOT NULL,
    generated_at timestamp with time zone DEFAULT now(),
    owner_id integer NOT NULL
);


--
-- Name: documents_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.documents_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: documents_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.documents_id_seq OWNED BY public.documents.id;


--
-- Name: quarters; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.quarters (
    id integer NOT NULL,
    cemetery_id integer NOT NULL,
    name character varying(100) NOT NULL,
    status character varying(50),
    created_at timestamp with time zone DEFAULT now(),
    owner_id integer NOT NULL
);


--
-- Name: quarters_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.quarters_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: quarters_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.quarters_id_seq OWNED BY public.quarters.id;


--
-- Name: roles; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.roles (
    id integer NOT NULL,
    name character varying(50) NOT NULL,
    description character varying(255)
);


--
-- Name: roles_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.roles_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: roles_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.roles_id_seq OWNED BY public.roles.id;


--
-- Name: task_statuses; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.task_statuses (
    id integer NOT NULL,
    task_id character varying(255) NOT NULL,
    name character varying(100) NOT NULL,
    status character varying(50) NOT NULL,
    result text,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone,
    owner_id integer NOT NULL
);


--
-- Name: task_statuses_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.task_statuses_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: task_statuses_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.task_statuses_id_seq OWNED BY public.task_statuses.id;


--
-- Name: user_roles; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.user_roles (
    user_id integer NOT NULL,
    role_id integer NOT NULL
);


--
-- Name: users; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.users (
    id integer NOT NULL,
    username character varying(100) NOT NULL,
    password_hash character varying(255) NOT NULL,
    full_name character varying(255) NOT NULL,
    is_active boolean,
    created_at timestamp with time zone DEFAULT now(),
    last_login timestamp with time zone
);


--
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.users_id_seq
    AS integer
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
-- Name: applications id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.applications ALTER COLUMN id SET DEFAULT nextval('public.applications_id_seq'::regclass);


--
-- Name: audit_log id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.audit_log ALTER COLUMN id SET DEFAULT nextval('public.audit_log_id_seq'::regclass);


--
-- Name: burial_places id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.burial_places ALTER COLUMN id SET DEFAULT nextval('public.burial_places_id_seq'::regclass);


--
-- Name: burials id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.burials ALTER COLUMN id SET DEFAULT nextval('public.burials_id_seq'::regclass);


--
-- Name: cemeteries id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cemeteries ALTER COLUMN id SET DEFAULT nextval('public.cemeteries_id_seq'::regclass);


--
-- Name: documents id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.documents ALTER COLUMN id SET DEFAULT nextval('public.documents_id_seq'::regclass);


--
-- Name: quarters id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.quarters ALTER COLUMN id SET DEFAULT nextval('public.quarters_id_seq'::regclass);


--
-- Name: roles id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.roles ALTER COLUMN id SET DEFAULT nextval('public.roles_id_seq'::regclass);


--
-- Name: task_statuses id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.task_statuses ALTER COLUMN id SET DEFAULT nextval('public.task_statuses_id_seq'::regclass);


--
-- Name: users id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);


--
-- Data for Name: applications; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.applications (id, kind, status, applicant_full_name, applicant_phone, applicant_address, applicant_passport, deceased_full_name, deceased_birth_date, deceased_death_date, burial_date, requested_cemetery_id, requested_quarter_id, requested_burial_place_id, requested_burial_number, responsible_person_full_name, responsible_person_phone, ritual_company, notes, source, registered_by_user_id, created_at, updated_at, owner_id) FROM stdin;
\.


--
-- Data for Name: audit_log; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.audit_log (id, user_id, action, table_name, record_id, old_value, new_value, ip_address, created_at) FROM stdin;
1	2	login	users	2	\N	\N	\N	2026-05-04 20:27:11.870234+03
\.


--
-- Data for Name: burial_places; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.burial_places (id, cemetery_id, quarter_id, place_number, place_type, status, width_m, height_m, area_sq_m, x, y, width, height, rotation, shape, notes, created_at, updated_at, owner_id) FROM stdin;
\.


--
-- Data for Name: burials; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.burials (id, quarter_id, cemetery_id, burial_place_id, burial_number, type, status, deceased_full_name, deceased_birth_date, deceased_death_date, burial_date, responsible_person_full_name, responsible_person_phone, funeral_company, notes, created_at, updated_at, owner_id) FROM stdin;
\.


--
-- Data for Name: cemeteries; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.cemeteries (id, name, status, area, has_quarters, address, created_at, updated_at, owner_id) FROM stdin;
\.


--
-- Data for Name: documents; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.documents (id, burial_id, document_type, file_path, generated_at, owner_id) FROM stdin;
\.


--
-- Data for Name: quarters; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.quarters (id, cemetery_id, name, status, created_at, owner_id) FROM stdin;
\.


--
-- Data for Name: roles; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.roles (id, name, description) FROM stdin;
1	admin	полный доступ ко всем данным
2	manager	основной пользователь desktop-клиента, работа с заявлениями, кладбищами, захоронениями и отчетами
\.


--
-- Data for Name: task_statuses; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.task_statuses (id, task_id, name, status, result, created_at, updated_at, owner_id) FROM stdin;
\.


--
-- Data for Name: user_roles; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.user_roles (user_id, role_id) FROM stdin;
1	1
2	2
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.users (id, username, password_hash, full_name, is_active, created_at, last_login) FROM stdin;
1	admin	$2b$12$tlVgBK0TMcEGYSLRwZAzLOT0sI8ZwbWrAeDzQzzQsoiIl7RzjIARu	Администратор	t	2026-05-04 20:25:41.618839+03	\N
2	manager	$2b$12$ujdvfNUpnyhqUlnThiJffOBuTLR6/H2XLB3vWNNsX6FWpoJKxK/lC	Менеджер	t	2026-05-04 20:25:41.618839+03	\N
\.


--
-- Name: applications_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.applications_id_seq', 1, false);


--
-- Name: audit_log_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.audit_log_id_seq', 1, true);


--
-- Name: burial_places_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.burial_places_id_seq', 1, false);


--
-- Name: burials_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.burials_id_seq', 1, false);


--
-- Name: cemeteries_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.cemeteries_id_seq', 1, false);


--
-- Name: documents_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.documents_id_seq', 1, false);


--
-- Name: quarters_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.quarters_id_seq', 1, false);


--
-- Name: roles_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.roles_id_seq', 2, true);


--
-- Name: task_statuses_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.task_statuses_id_seq', 1, false);


--
-- Name: users_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.users_id_seq', 2, true);


--
-- Name: applications applications_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.applications
    ADD CONSTRAINT applications_pkey PRIMARY KEY (id);


--
-- Name: audit_log audit_log_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.audit_log
    ADD CONSTRAINT audit_log_pkey PRIMARY KEY (id);


--
-- Name: burial_places burial_places_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.burial_places
    ADD CONSTRAINT burial_places_pkey PRIMARY KEY (id);


--
-- Name: burials burials_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.burials
    ADD CONSTRAINT burials_pkey PRIMARY KEY (id);


--
-- Name: cemeteries cemeteries_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cemeteries
    ADD CONSTRAINT cemeteries_pkey PRIMARY KEY (id);


--
-- Name: documents documents_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.documents
    ADD CONSTRAINT documents_pkey PRIMARY KEY (id);


--
-- Name: quarters quarters_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.quarters
    ADD CONSTRAINT quarters_pkey PRIMARY KEY (id);


--
-- Name: roles roles_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.roles
    ADD CONSTRAINT roles_pkey PRIMARY KEY (id);


--
-- Name: task_statuses task_statuses_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.task_statuses
    ADD CONSTRAINT task_statuses_pkey PRIMARY KEY (id);


--
-- Name: user_roles user_roles_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_roles
    ADD CONSTRAINT user_roles_pkey PRIMARY KEY (user_id, role_id);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: ix_applications_burial_date; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_applications_burial_date ON public.applications USING btree (burial_date);


--
-- Name: ix_applications_deceased_death_date; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_applications_deceased_death_date ON public.applications USING btree (deceased_death_date);


--
-- Name: ix_applications_deceased_full_name; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_applications_deceased_full_name ON public.applications USING btree (deceased_full_name);


--
-- Name: ix_applications_owner_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_applications_owner_id ON public.applications USING btree (owner_id);


--
-- Name: ix_applications_registered_by_user_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_applications_registered_by_user_id ON public.applications USING btree (registered_by_user_id);


--
-- Name: ix_applications_requested_burial_place_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_applications_requested_burial_place_id ON public.applications USING btree (requested_burial_place_id);


--
-- Name: ix_applications_requested_cemetery_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_applications_requested_cemetery_id ON public.applications USING btree (requested_cemetery_id);


--
-- Name: ix_applications_requested_quarter_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_applications_requested_quarter_id ON public.applications USING btree (requested_quarter_id);


--
-- Name: ix_audit_log_user_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_audit_log_user_id ON public.audit_log USING btree (user_id);


--
-- Name: ix_burial_places_cemetery_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_burial_places_cemetery_id ON public.burial_places USING btree (cemetery_id);


--
-- Name: ix_burial_places_owner_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_burial_places_owner_id ON public.burial_places USING btree (owner_id);


--
-- Name: ix_burial_places_place_number; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_burial_places_place_number ON public.burial_places USING btree (place_number);


--
-- Name: ix_burial_places_quarter_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_burial_places_quarter_id ON public.burial_places USING btree (quarter_id);


--
-- Name: ix_burial_places_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_burial_places_status ON public.burial_places USING btree (status);


--
-- Name: ix_burials_burial_date; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_burials_burial_date ON public.burials USING btree (burial_date);


--
-- Name: ix_burials_burial_number; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_burials_burial_number ON public.burials USING btree (burial_number);


--
-- Name: ix_burials_burial_place_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_burials_burial_place_id ON public.burials USING btree (burial_place_id);


--
-- Name: ix_burials_cemetery_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_burials_cemetery_id ON public.burials USING btree (cemetery_id);


--
-- Name: ix_burials_deceased_full_name; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_burials_deceased_full_name ON public.burials USING btree (deceased_full_name);


--
-- Name: ix_burials_owner_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_burials_owner_id ON public.burials USING btree (owner_id);


--
-- Name: ix_burials_quarter_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_burials_quarter_id ON public.burials USING btree (quarter_id);


--
-- Name: ix_cemeteries_name; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_cemeteries_name ON public.cemeteries USING btree (name);


--
-- Name: ix_cemeteries_owner_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_cemeteries_owner_id ON public.cemeteries USING btree (owner_id);


--
-- Name: ix_documents_burial_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_documents_burial_id ON public.documents USING btree (burial_id);


--
-- Name: ix_documents_owner_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_documents_owner_id ON public.documents USING btree (owner_id);


--
-- Name: ix_quarters_cemetery_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_quarters_cemetery_id ON public.quarters USING btree (cemetery_id);


--
-- Name: ix_quarters_owner_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_quarters_owner_id ON public.quarters USING btree (owner_id);


--
-- Name: ix_roles_name; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ix_roles_name ON public.roles USING btree (name);


--
-- Name: ix_task_statuses_owner_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_task_statuses_owner_id ON public.task_statuses USING btree (owner_id);


--
-- Name: ix_task_statuses_task_id; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ix_task_statuses_task_id ON public.task_statuses USING btree (task_id);


--
-- Name: ix_users_username; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ix_users_username ON public.users USING btree (username);


--
-- Name: applications applications_owner_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.applications
    ADD CONSTRAINT applications_owner_id_fkey FOREIGN KEY (owner_id) REFERENCES public.users(id);


--
-- Name: applications applications_registered_by_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.applications
    ADD CONSTRAINT applications_registered_by_user_id_fkey FOREIGN KEY (registered_by_user_id) REFERENCES public.users(id);


--
-- Name: applications applications_requested_burial_place_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.applications
    ADD CONSTRAINT applications_requested_burial_place_id_fkey FOREIGN KEY (requested_burial_place_id) REFERENCES public.burial_places(id) ON DELETE SET NULL;


--
-- Name: applications applications_requested_cemetery_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.applications
    ADD CONSTRAINT applications_requested_cemetery_id_fkey FOREIGN KEY (requested_cemetery_id) REFERENCES public.cemeteries(id) ON DELETE SET NULL;


--
-- Name: applications applications_requested_quarter_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.applications
    ADD CONSTRAINT applications_requested_quarter_id_fkey FOREIGN KEY (requested_quarter_id) REFERENCES public.quarters(id) ON DELETE SET NULL;


--
-- Name: audit_log audit_log_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.audit_log
    ADD CONSTRAINT audit_log_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- Name: burial_places burial_places_cemetery_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.burial_places
    ADD CONSTRAINT burial_places_cemetery_id_fkey FOREIGN KEY (cemetery_id) REFERENCES public.cemeteries(id) ON DELETE CASCADE;


--
-- Name: burial_places burial_places_owner_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.burial_places
    ADD CONSTRAINT burial_places_owner_id_fkey FOREIGN KEY (owner_id) REFERENCES public.users(id);


--
-- Name: burial_places burial_places_quarter_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.burial_places
    ADD CONSTRAINT burial_places_quarter_id_fkey FOREIGN KEY (quarter_id) REFERENCES public.quarters(id) ON DELETE SET NULL;


--
-- Name: burials burials_burial_place_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.burials
    ADD CONSTRAINT burials_burial_place_id_fkey FOREIGN KEY (burial_place_id) REFERENCES public.burial_places(id) ON DELETE SET NULL;


--
-- Name: burials burials_cemetery_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.burials
    ADD CONSTRAINT burials_cemetery_id_fkey FOREIGN KEY (cemetery_id) REFERENCES public.cemeteries(id) ON DELETE CASCADE;


--
-- Name: burials burials_owner_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.burials
    ADD CONSTRAINT burials_owner_id_fkey FOREIGN KEY (owner_id) REFERENCES public.users(id);


--
-- Name: burials burials_quarter_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.burials
    ADD CONSTRAINT burials_quarter_id_fkey FOREIGN KEY (quarter_id) REFERENCES public.quarters(id) ON DELETE SET NULL;


--
-- Name: cemeteries cemeteries_owner_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cemeteries
    ADD CONSTRAINT cemeteries_owner_id_fkey FOREIGN KEY (owner_id) REFERENCES public.users(id);


--
-- Name: documents documents_burial_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.documents
    ADD CONSTRAINT documents_burial_id_fkey FOREIGN KEY (burial_id) REFERENCES public.burials(id) ON DELETE CASCADE;


--
-- Name: documents documents_owner_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.documents
    ADD CONSTRAINT documents_owner_id_fkey FOREIGN KEY (owner_id) REFERENCES public.users(id);


--
-- Name: quarters quarters_cemetery_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.quarters
    ADD CONSTRAINT quarters_cemetery_id_fkey FOREIGN KEY (cemetery_id) REFERENCES public.cemeteries(id) ON DELETE CASCADE;


--
-- Name: quarters quarters_owner_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.quarters
    ADD CONSTRAINT quarters_owner_id_fkey FOREIGN KEY (owner_id) REFERENCES public.users(id);


--
-- Name: task_statuses task_statuses_owner_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.task_statuses
    ADD CONSTRAINT task_statuses_owner_id_fkey FOREIGN KEY (owner_id) REFERENCES public.users(id);


--
-- Name: user_roles user_roles_role_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_roles
    ADD CONSTRAINT user_roles_role_id_fkey FOREIGN KEY (role_id) REFERENCES public.roles(id) ON DELETE CASCADE;


--
-- Name: user_roles user_roles_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_roles
    ADD CONSTRAINT user_roles_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- PostgreSQL database dump complete
--

\unrestrict 3950eGfciID6yNtZyenWDCMDmj5jjbBoWtGvjcHVhhyhdBVG1tsjKJv8tnjqMFa

