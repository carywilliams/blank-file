-- Blank File: learning progress for one signed-in learner per account.
-- Every table is private to its owner through row-level security.
-- Run once in the Supabase SQL editor, or apply as a migration.

create table if not exists public.learner_state (
  user_id    uuid primary key default auth.uid() references auth.users (id) on delete cascade,
  state      jsonb not null,                    -- the app's full state document (schema version in state.v)
  updated_at timestamptz not null default now()
);

create table if not exists public.competencies (
  user_id            uuid not null default auth.uid() references auth.users (id) on delete cascade,
  comp_id            text not null,
  course_id          text,
  status             text not null,             -- not_introduced, learning, practicing, demonstrated, mastered, review_required
  review_stage       integer not null default 0,
  due_at             timestamptz,               -- next retention review
  independent_solves integer not null default 0,
  assisted_solves    integer not null default 0,
  fails              integer not null default 0,
  needs_practice     boolean not null default false,
  mastered_once      boolean not null default false,
  last_activity_at   timestamptz,
  primary key (user_id, comp_id)
);

create table if not exists public.attempts (     -- one row per finished exercise
  id               uuid primary key,
  user_id          uuid not null default auth.uid() references auth.users (id) on delete cascade,
  item_id          text not null,
  title            text,
  course_id        text,
  comp_id          text,
  kind             text,                         -- write, predict, answer, choice, sql
  mode             text,                         -- learn, practice, review, check, diag, sim, project
  solved           boolean not null,
  assist_level     text,                         -- independent, minor, extensive, answer
  submissions      integer not null default 0,
  hints            integer not null default 0,
  tutor_messages   integer not null default 0,
  solution_viewed  boolean not null default false,
  seconds          integer not null default 0,
  created_at       timestamptz not null default now()
);

create table if not exists public.submissions (  -- one row per press of Check answer
  id         uuid primary key,
  user_id    uuid not null default auth.uid() references auth.users (id) on delete cascade,
  item_id    text not null,
  course_id  text,
  mode       text,
  content    text not null,                      -- the code, query or answer as submitted
  passed     boolean not null,
  summary    text,
  created_at timestamptz not null default now()
);

create table if not exists public.assessments (  -- section checks, reviews, placement checks, practice assessments
  id         uuid primary key,
  user_id    uuid not null default auth.uid() references auth.users (id) on delete cascade,
  kind       text not null,                      -- check, review, diag, sim
  ref        text,                               -- section id or degree course id
  course_id  text,
  solved     integer not null,
  total      integer not null,
  passed     boolean,
  created_at timestamptz not null default now()
);

create table if not exists public.drafts (       -- unfinished work, per exercise
  user_id    uuid not null default auth.uid() references auth.users (id) on delete cascade,
  item_id    text not null,
  content    text not null,
  updated_at timestamptz not null default now(),
  primary key (user_id, item_id)
);

create index if not exists attempts_user_time    on public.attempts (user_id, created_at desc);
create index if not exists submissions_user_item on public.submissions (user_id, item_id, created_at desc);
create index if not exists competencies_due      on public.competencies (user_id, due_at);

do $$
declare t text;
begin
  foreach t in array array['learner_state', 'competencies', 'attempts', 'submissions', 'assessments', 'drafts'] loop
    execute format('alter table public.%I enable row level security', t);
    execute format('drop policy if exists "own rows" on public.%I', t);
    execute format('create policy "own rows" on public.%I for all to authenticated using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()))', t);
  end loop;
end $$;
