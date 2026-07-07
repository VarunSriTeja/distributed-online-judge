--
-- PostgreSQL database dump
--

\restrict wSe3AebD0tNIkr3T6cjlu5zG9F9aWwrDrldrdPgq4xWsAFY0a8BqpMZh2IyF3Fh

-- Dumped from database version 16.14
-- Dumped by pg_dump version 16.14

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

--
-- Name: difficulty; Type: TYPE; Schema: public; Owner: judge_user
--

CREATE TYPE public.difficulty AS ENUM (
    'EASY',
    'MEDIUM',
    'HARD'
);


ALTER TYPE public.difficulty OWNER TO judge_user;

--
-- Name: language; Type: TYPE; Schema: public; Owner: judge_user
--

CREATE TYPE public.language AS ENUM (
    'PYTHON',
    'CPP'
);


ALTER TYPE public.language OWNER TO judge_user;

--
-- Name: submission_status; Type: TYPE; Schema: public; Owner: judge_user
--

CREATE TYPE public.submission_status AS ENUM (
    'QUEUED',
    'RUNNING',
    'COMPLETED',
    'FAILED'
);


ALTER TYPE public.submission_status OWNER TO judge_user;

--
-- Name: user_role; Type: TYPE; Schema: public; Owner: judge_user
--

CREATE TYPE public.user_role AS ENUM (
    'USER',
    'ADMIN'
);


ALTER TYPE public.user_role OWNER TO judge_user;

--
-- Name: verdict; Type: TYPE; Schema: public; Owner: judge_user
--

CREATE TYPE public.verdict AS ENUM (
    'PENDING',
    'ACCEPTED',
    'WRONG_ANSWER',
    'TIME_LIMIT_EXCEEDED',
    'RUNTIME_ERROR',
    'COMPILATION_ERROR',
    'INTERNAL_ERROR'
);


ALTER TYPE public.verdict OWNER TO judge_user;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: alembic_version; Type: TABLE; Schema: public; Owner: judge_user
--

CREATE TABLE public.alembic_version (
    version_num character varying(32) NOT NULL
);


ALTER TABLE public.alembic_version OWNER TO judge_user;

--
-- Name: problems; Type: TABLE; Schema: public; Owner: judge_user
--

CREATE TABLE public.problems (
    id integer NOT NULL,
    title character varying(200) NOT NULL,
    slug character varying(200) NOT NULL,
    difficulty public.difficulty NOT NULL,
    statement text NOT NULL,
    input_format text NOT NULL,
    output_format text NOT NULL,
    constraints text NOT NULL,
    sample_input text NOT NULL,
    sample_output text NOT NULL,
    created_by integer NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.problems OWNER TO judge_user;

--
-- Name: problems_id_seq; Type: SEQUENCE; Schema: public; Owner: judge_user
--

CREATE SEQUENCE public.problems_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.problems_id_seq OWNER TO judge_user;

--
-- Name: problems_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: judge_user
--

ALTER SEQUENCE public.problems_id_seq OWNED BY public.problems.id;


--
-- Name: submissions; Type: TABLE; Schema: public; Owner: judge_user
--

CREATE TABLE public.submissions (
    id integer NOT NULL,
    user_id integer NOT NULL,
    problem_id integer NOT NULL,
    language public.language NOT NULL,
    source_code text NOT NULL,
    status public.submission_status NOT NULL,
    verdict public.verdict NOT NULL,
    runtime_ms integer,
    memory_kb integer,
    error_message text,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.submissions OWNER TO judge_user;

--
-- Name: submissions_id_seq; Type: SEQUENCE; Schema: public; Owner: judge_user
--

CREATE SEQUENCE public.submissions_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.submissions_id_seq OWNER TO judge_user;

--
-- Name: submissions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: judge_user
--

ALTER SEQUENCE public.submissions_id_seq OWNED BY public.submissions.id;


--
-- Name: test_cases; Type: TABLE; Schema: public; Owner: judge_user
--

CREATE TABLE public.test_cases (
    id integer NOT NULL,
    problem_id integer NOT NULL,
    input_data text NOT NULL,
    expected_output text NOT NULL,
    is_sample boolean NOT NULL,
    is_hidden boolean NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.test_cases OWNER TO judge_user;

--
-- Name: test_cases_id_seq; Type: SEQUENCE; Schema: public; Owner: judge_user
--

CREATE SEQUENCE public.test_cases_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.test_cases_id_seq OWNER TO judge_user;

--
-- Name: test_cases_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: judge_user
--

ALTER SEQUENCE public.test_cases_id_seq OWNED BY public.test_cases.id;


--
-- Name: users; Type: TABLE; Schema: public; Owner: judge_user
--

CREATE TABLE public.users (
    id integer NOT NULL,
    name character varying(100) NOT NULL,
    email character varying(255) NOT NULL,
    hashed_password character varying(255) NOT NULL,
    role public.user_role NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.users OWNER TO judge_user;

--
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: judge_user
--

CREATE SEQUENCE public.users_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.users_id_seq OWNER TO judge_user;

--
-- Name: users_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: judge_user
--

ALTER SEQUENCE public.users_id_seq OWNED BY public.users.id;


--
-- Name: problems id; Type: DEFAULT; Schema: public; Owner: judge_user
--

ALTER TABLE ONLY public.problems ALTER COLUMN id SET DEFAULT nextval('public.problems_id_seq'::regclass);


--
-- Name: submissions id; Type: DEFAULT; Schema: public; Owner: judge_user
--

ALTER TABLE ONLY public.submissions ALTER COLUMN id SET DEFAULT nextval('public.submissions_id_seq'::regclass);


--
-- Name: test_cases id; Type: DEFAULT; Schema: public; Owner: judge_user
--

ALTER TABLE ONLY public.test_cases ALTER COLUMN id SET DEFAULT nextval('public.test_cases_id_seq'::regclass);


--
-- Name: users id; Type: DEFAULT; Schema: public; Owner: judge_user
--

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);


--
-- Data for Name: alembic_version; Type: TABLE DATA; Schema: public; Owner: judge_user
--

COPY public.alembic_version (version_num) FROM stdin;
9ed716712396
\.


--
-- Data for Name: problems; Type: TABLE DATA; Schema: public; Owner: judge_user
--

COPY public.problems (id, title, slug, difficulty, statement, input_format, output_format, constraints, sample_input, sample_output, created_by, created_at, updated_at) FROM stdin;
1	Maximum of Three Numbers	maximum-of-three-numbers	EASY	Given three integers a, b, and c, print the maximum among them.	Three space-separated integers a, b, and c.	Print a single integer, the maximum of the three numbers.	-10^9 <= a, b, c <= 10^9	3 7 5	7	1	2026-07-07 21:17:26.828711+00	2026-07-07 21:17:26.828711+00
2	Add Two Numbers	add-two-numbers	EASY	Given two integers a and b, print their sum.	Two space-separated integers a and b.	Print a single integer, the sum of a and b.	-10^9 <= a, b <= 10^9	2 3	5	1	2026-07-07 21:24:13.49036+00	2026-07-07 21:24:13.49036+00
3	Even or Odd	even-or-odd	EASY	Given an integer n, print EVEN if it is even, otherwise print ODD.	A single integer n.	Print EVEN or ODD.	-10^9 <= n <= 10^9	4	EVEN	1	2026-07-07 21:24:13.551325+00	2026-07-07 21:24:13.551325+00
4	Factorial	factorial	EASY	Given a non-negative integer n, print n factorial.	A single integer n.	Print n!.	0 <= n <= 12	5	120	1	2026-07-07 21:24:13.570429+00	2026-07-07 21:24:13.570429+00
5	Reverse a String	reverse-a-string	EASY	Given a string s, print the reverse of the string.	A single line containing string s.	Print the reversed string.	1 <= length of s <= 1000	hello	olleh	1	2026-07-07 21:24:13.587042+00	2026-07-07 21:24:13.587042+00
6	Count Vowels	count-vowels	EASY	Given a lowercase string s, count the number of vowels in it.	A single lowercase string s.	Print the number of vowels.	1 <= length of s <= 1000	education	5	1	2026-07-07 21:24:13.603403+00	2026-07-07 21:24:13.603403+00
7	Array Sum	array-sum	EASY	Given an array of n integers, print the sum of all elements.	First line contains n. Second line contains n space-separated integers.	Print the sum of the array.	1 <= n <= 10^5, -10^9 <= ai <= 10^9	5\n1 2 3 4 5	15	1	2026-07-07 21:24:13.619471+00	2026-07-07 21:24:13.619471+00
8	Palindrome Check	palindrome-check	EASY	Given a string s, print YES if it is a palindrome, otherwise print NO.	A single string s.	Print YES or NO.	1 <= length of s <= 1000	racecar	YES	1	2026-07-07 21:24:13.637659+00	2026-07-07 21:24:13.637659+00
9	Second Largest	second-largest	MEDIUM	Given n distinct integers, print the second largest integer.	First line contains n. Second line contains n distinct integers.	Print the second largest integer.	2 <= n <= 10^5	5\n4 1 7 3 9	7	1	2026-07-07 21:24:13.654233+00	2026-07-07 21:24:13.654233+00
10	Balanced Parentheses	balanced-parentheses	MEDIUM	Given a string containing only parentheses characters '(' and ')', print YES if it is balanced, otherwise print NO.	A single string s containing only '(' and ')'.	Print YES or NO.	1 <= length of s <= 10^5	(()())	YES	1	2026-07-07 21:24:13.676835+00	2026-07-07 21:24:13.676835+00
\.


--
-- Data for Name: submissions; Type: TABLE DATA; Schema: public; Owner: judge_user
--

COPY public.submissions (id, user_id, problem_id, language, source_code, status, verdict, runtime_ms, memory_kb, error_message, created_at, updated_at) FROM stdin;
1	2	1	PYTHON	a, b, c = map(int, input().split())\nprint(max(a, b, c))	COMPLETED	ACCEPTED	137	1024	\N	2026-07-07 21:20:34.344401+00	2026-07-07 21:20:34.83391+00
2	2	1	PYTHON	#include <bits/stdc++.h>\nusing namespace std;\n\nint main() {\n    long long a, b, c;\n    cin >> a >> b >> c;\n    cout << max({a, b, c}) << endl;\n    return 0;\n}	COMPLETED	RUNTIME_ERROR	66	1024	  File "/sandbox/main.py", line 2\n    using namespace std;\n          ^^^^^^^^^\nSyntaxError: invalid syntax\n	2026-07-07 21:21:12.272013+00	2026-07-07 21:21:12.391053+00
3	2	1	CPP	#include <bits/stdc++.h>\nusing namespace std;\n\nint main() {\n    long long a, b, c;\n    cin >> a >> b >> c;\n    cout << max({a, b, c}) << endl;\n    return 0;\n}	COMPLETED	ACCEPTED	68	1024	\N	2026-07-07 21:21:27.051102+00	2026-07-07 21:21:27.153738+00
\.


--
-- Data for Name: test_cases; Type: TABLE DATA; Schema: public; Owner: judge_user
--

COPY public.test_cases (id, problem_id, input_data, expected_output, is_sample, is_hidden, created_at) FROM stdin;
1	1	3 7 5	7	t	f	2026-07-07 21:18:10.697208+00
2	1	10 2 8	10	f	t	2026-07-07 21:18:28.456124+00
3	1	-5 -2 -9	-2	f	t	2026-07-07 21:18:58.847142+00
4	1	100 100 99	100	f	t	2026-07-07 21:19:10.387742+00
5	2	2 3	5	t	f	2026-07-07 21:24:13.508744+00
6	2	10 20	30	f	t	2026-07-07 21:24:13.518298+00
7	2	-5 7	2	f	t	2026-07-07 21:24:13.52377+00
8	1	3 7 5	7	t	f	2026-07-07 21:24:13.534707+00
9	1	10 2 8	10	f	t	2026-07-07 21:24:13.538763+00
10	1	-5 -2 -9	-2	f	t	2026-07-07 21:24:13.54306+00
11	3	4	EVEN	t	f	2026-07-07 21:24:13.556013+00
12	3	7	ODD	f	t	2026-07-07 21:24:13.561083+00
13	3	0	EVEN	f	t	2026-07-07 21:24:13.566151+00
14	4	5	120	t	f	2026-07-07 21:24:13.574385+00
15	4	0	1	f	t	2026-07-07 21:24:13.578708+00
16	4	7	5040	f	t	2026-07-07 21:24:13.58227+00
17	5	hello	olleh	t	f	2026-07-07 21:24:13.591381+00
18	5	judge	egduj	f	t	2026-07-07 21:24:13.596125+00
19	5	a	a	f	t	2026-07-07 21:24:13.59967+00
20	6	education	5	t	f	2026-07-07 21:24:13.607249+00
21	6	rhythm	0	f	t	2026-07-07 21:24:13.61177+00
22	6	aeiou	5	f	t	2026-07-07 21:24:13.615246+00
23	7	5\n1 2 3 4 5	15	t	f	2026-07-07 21:24:13.623808+00
24	7	3\n-1 -2 -3	-6	f	t	2026-07-07 21:24:13.628447+00
25	7	1\n100	100	f	t	2026-07-07 21:24:13.631966+00
26	8	racecar	YES	t	f	2026-07-07 21:24:13.642179+00
27	8	hello	NO	f	t	2026-07-07 21:24:13.646312+00
28	8	madam	YES	f	t	2026-07-07 21:24:13.650091+00
29	9	5\n4 1 7 3 9	7	t	f	2026-07-07 21:24:13.660866+00
30	9	4\n10 20 30 40	30	f	t	2026-07-07 21:24:13.667178+00
31	9	2\n-5 -1	-5	f	t	2026-07-07 21:24:13.671792+00
32	10	(()())	YES	t	f	2026-07-07 21:24:13.684064+00
33	10	(()	NO	f	t	2026-07-07 21:24:13.695551+00
34	10	)(	NO	f	t	2026-07-07 21:24:13.703221+00
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: judge_user
--

COPY public.users (id, name, email, hashed_password, role, created_at) FROM stdin;
1	Admin	admin@example.com	$2b$12$yTmhNOO4V7JfalwD24QVHulyHTrmBF1bhev6a7f5YMKviTEBZogFW	ADMIN	2026-07-07 21:15:37.342186+00
2	Varun	varun@example.com	$2b$12$p6.QqGWedR4aWMdg.Xi.gugHnPJiBZutaxVoRV9oF6h96Co1D0QFi	USER	2026-07-07 21:15:54.763079+00
\.


--
-- Name: problems_id_seq; Type: SEQUENCE SET; Schema: public; Owner: judge_user
--

SELECT pg_catalog.setval('public.problems_id_seq', 10, true);


--
-- Name: submissions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: judge_user
--

SELECT pg_catalog.setval('public.submissions_id_seq', 3, true);


--
-- Name: test_cases_id_seq; Type: SEQUENCE SET; Schema: public; Owner: judge_user
--

SELECT pg_catalog.setval('public.test_cases_id_seq', 34, true);


--
-- Name: users_id_seq; Type: SEQUENCE SET; Schema: public; Owner: judge_user
--

SELECT pg_catalog.setval('public.users_id_seq', 2, true);


--
-- Name: alembic_version alembic_version_pkc; Type: CONSTRAINT; Schema: public; Owner: judge_user
--

ALTER TABLE ONLY public.alembic_version
    ADD CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num);


--
-- Name: problems problems_pkey; Type: CONSTRAINT; Schema: public; Owner: judge_user
--

ALTER TABLE ONLY public.problems
    ADD CONSTRAINT problems_pkey PRIMARY KEY (id);


--
-- Name: submissions submissions_pkey; Type: CONSTRAINT; Schema: public; Owner: judge_user
--

ALTER TABLE ONLY public.submissions
    ADD CONSTRAINT submissions_pkey PRIMARY KEY (id);


--
-- Name: test_cases test_cases_pkey; Type: CONSTRAINT; Schema: public; Owner: judge_user
--

ALTER TABLE ONLY public.test_cases
    ADD CONSTRAINT test_cases_pkey PRIMARY KEY (id);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: judge_user
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: ix_problems_slug; Type: INDEX; Schema: public; Owner: judge_user
--

CREATE UNIQUE INDEX ix_problems_slug ON public.problems USING btree (slug);


--
-- Name: ix_users_email; Type: INDEX; Schema: public; Owner: judge_user
--

CREATE UNIQUE INDEX ix_users_email ON public.users USING btree (email);


--
-- Name: problems problems_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: judge_user
--

ALTER TABLE ONLY public.problems
    ADD CONSTRAINT problems_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.users(id);


--
-- Name: submissions submissions_problem_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: judge_user
--

ALTER TABLE ONLY public.submissions
    ADD CONSTRAINT submissions_problem_id_fkey FOREIGN KEY (problem_id) REFERENCES public.problems(id);


--
-- Name: submissions submissions_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: judge_user
--

ALTER TABLE ONLY public.submissions
    ADD CONSTRAINT submissions_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- Name: test_cases test_cases_problem_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: judge_user
--

ALTER TABLE ONLY public.test_cases
    ADD CONSTRAINT test_cases_problem_id_fkey FOREIGN KEY (problem_id) REFERENCES public.problems(id) ON DELETE CASCADE;


--
-- PostgreSQL database dump complete
--

\unrestrict wSe3AebD0tNIkr3T6cjlu5zG9F9aWwrDrldrdPgq4xWsAFY0a8BqpMZh2IyF3Fh

