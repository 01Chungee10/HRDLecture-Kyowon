-- HRD 강의용 독립 프로젝트에 적용합니다. 기존 업무용 프로젝트에는 적용하지 않습니다.
-- Supabase Auth의 Anonymous sign-ins를 켠 뒤, SQL Editor에서 전체를 실행합니다.
begin;
create schema if not exists hrd_demo;
revoke all on schema hrd_demo from public, anon, authenticated;

create table if not exists hrd_demo.rooms (
 id uuid primary key default gen_random_uuid(),
 code text unique not null,
 owner_id uuid not null,
 title text not null check(length(title) between 2 and 100),
 created_at timestamptz not null default now(),
 expires_at timestamptz not null default now()+interval '72 hours',
 is_open boolean not null default true
);
create table if not exists hrd_demo.members (
 room_id uuid references hrd_demo.rooms(id) on delete cascade,
 user_id uuid not null,
 alias text not null check(length(alias) between 1 and 24),
 joined_at timestamptz not null default now(),
 primary key(room_id,user_id)
);
create table if not exists hrd_demo.questions (
 id uuid primary key default gen_random_uuid(),
 room_id uuid not null references hrd_demo.rooms(id) on delete cascade,
 user_id uuid not null,
 body text not null check(length(body) between 2 and 600),
 answer text not null default '' check(length(answer)<=1200),
 created_at timestamptz not null default now()
);
create table if not exists hrd_demo.votes (
 room_id uuid not null references hrd_demo.rooms(id) on delete cascade,
 question_id uuid not null references hrd_demo.questions(id) on delete cascade,
 user_id uuid not null,
 primary key(question_id,user_id)
);
create table if not exists hrd_demo.responses (
 room_id uuid not null references hrd_demo.rooms(id) on delete cascade,
 user_id uuid not null,
 kind text not null check(kind in ('poll','quiz','reaction')),
 value integer not null,
 created_at timestamptz not null default now(),
 primary key(room_id,user_id,kind),
 check((kind='poll' and value between 0 and 3) or
       (kind='quiz' and value between 0 and 1) or
       (kind='reaction' and value between 1 and 5))
);
alter table hrd_demo.rooms enable row level security;
alter table hrd_demo.members enable row level security;
alter table hrd_demo.questions enable row level security;
alter table hrd_demo.votes enable row level security;
alter table hrd_demo.responses enable row level security;

-- 외부에는 변경 알림만 노출합니다. 질문·답변·집계는 회원 확인을 거친 RPC로 반환합니다.
create table if not exists public.hrd_demo_events (
 room_id uuid primary key references hrd_demo.rooms(id) on delete cascade,
 revision bigint not null default 0,
 changed_at timestamptz not null default now()
);
alter table public.hrd_demo_events enable row level security;
revoke all on public.hrd_demo_events from anon,authenticated;
grant select on public.hrd_demo_events to authenticated;

create or replace function public.hrd_demo_is_member(p_room uuid)
returns boolean language sql stable security definer set search_path='' as $$
 select auth.uid() is not null and exists(
  select 1 from hrd_demo.members m join hrd_demo.rooms r on r.id=m.room_id
  where m.room_id=p_room and m.user_id=auth.uid() and r.expires_at>now()
 );
$$;
drop policy if exists hrd_demo_member_read on public.hrd_demo_events;
create policy hrd_demo_member_read on public.hrd_demo_events for select to authenticated
using(public.hrd_demo_is_member(room_id));

create or replace function hrd_demo.require_member(p_room uuid,p_write boolean default false)
returns void language plpgsql security definer set search_path='' as $$
begin
 if not public.hrd_demo_is_member(p_room) then raise exception '참여 코드를 확인하고 먼저 참여해 주세요.'; end if;
 if p_write and not exists(select 1 from hrd_demo.rooms where id=p_room and is_open) then
  raise exception '이 시연방은 응답을 마쳤어요.';
 end if;
end;
$$;
create or replace function hrd_demo.touch(p_room uuid)
returns void language sql security definer set search_path='' as $$
 update public.hrd_demo_events set revision=revision+1,changed_at=clock_timestamp() where room_id=p_room;
$$;

create or replace function public.hrd_demo_create(p_title text,p_alias text)
returns jsonb language plpgsql security definer set search_path='' as $$
declare r hrd_demo.rooms; candidate text; attempt integer;
begin
 if auth.uid() is null then raise exception '먼저 연결해 주세요.'; end if;
 if (select count(*) from hrd_demo.rooms where owner_id=auth.uid() and created_at>now()-interval '1 day')>=5 then
  raise exception '오늘 만든 시연방을 사용해 주세요.';
 end if;
 for attempt in 1..5 loop
  candidate=upper(substr(replace(gen_random_uuid()::text,'-',''),1,8));
  begin
   insert into hrd_demo.rooms(code,owner_id,title) values(candidate,auth.uid(),trim(p_title)) returning * into r;
   exit;
  exception when unique_violation then if attempt=5 then raise; end if;
  end;
 end loop;
 insert into hrd_demo.members(room_id,user_id,alias) values(r.id,auth.uid(),trim(p_alias));
 insert into public.hrd_demo_events(room_id) values(r.id);
 return jsonb_build_object('id',r.id,'code',r.code,'title',r.title);
end;
$$;
create or replace function public.hrd_demo_join(p_code text,p_alias text)
returns jsonb language plpgsql security definer set search_path='' as $$
declare r hrd_demo.rooms;
begin
 if auth.uid() is null then raise exception '먼저 연결해 주세요.'; end if;
 select * into r from hrd_demo.rooms where code=upper(trim(p_code)) and expires_at>now();
 if not found then raise exception '유효한 시연방 코드를 확인해 주세요.'; end if;
 if not r.is_open and not exists(select 1 from hrd_demo.members where room_id=r.id and user_id=auth.uid()) then
  raise exception '이 시연방은 새 참여를 마쳤어요.';
 end if;
 if (select count(*) from hrd_demo.members where room_id=r.id)>=200 and not exists(
  select 1 from hrd_demo.members where room_id=r.id and user_id=auth.uid()) then
  raise exception '시연방 정원에 도달했어요.';
 end if;
 insert into hrd_demo.members(room_id,user_id,alias) values(r.id,auth.uid(),trim(p_alias))
 on conflict(room_id,user_id) do update set alias=excluded.alias;
 perform hrd_demo.touch(r.id);
 return jsonb_build_object('id',r.id,'code',r.code,'title',r.title);
end;
$$;
create or replace function public.hrd_demo_snapshot(p_room uuid)
returns jsonb language plpgsql security definer set search_path='' as $$
declare r hrd_demo.rooms; result jsonb;
begin
 perform hrd_demo.require_member(p_room);
 select * into r from hrd_demo.rooms where id=p_room;
 select jsonb_build_object(
 'id',r.id,'code',r.code,'title',r.title,'open',r.is_open,'host',r.owner_id=auth.uid(),
 'members',(select count(*) from hrd_demo.members where room_id=p_room),
 'questions',coalesce((select jsonb_agg(z order by z.votes desc,z.created_at) from (
  select q.id,q.body,q.answer,q.created_at,m.alias,
   (select count(*) from hrd_demo.votes v where v.question_id=q.id) as votes,
   exists(select 1 from hrd_demo.votes v where v.question_id=q.id and v.user_id=auth.uid()) as voted
  from hrd_demo.questions q join hrd_demo.members m on m.room_id=q.room_id and m.user_id=q.user_id
  where q.room_id=p_room
 ) z),'[]'::jsonb),
 'counts',coalesce((select jsonb_agg(z) from (
  select kind,value,count(*) as n from hrd_demo.responses where room_id=p_room group by kind,value
 ) z),'[]'::jsonb),
 'mine',coalesce((select jsonb_object_agg(kind,value) from hrd_demo.responses where room_id=p_room and user_id=auth.uid()),'{}'::jsonb)
 ) into result;
 return result;
end;
$$;
create or replace function public.hrd_demo_post(p_room uuid,p_body text)
returns uuid language plpgsql security definer set search_path='' as $$
declare new_id uuid;
begin
 perform hrd_demo.require_member(p_room,true);
 if (select count(*) from hrd_demo.questions where room_id=p_room and user_id=auth.uid())>=15 then
  raise exception '이 시연방에서는 질문 15개까지 올릴 수 있어요.';
 end if;
 insert into hrd_demo.questions(room_id,user_id,body) values(p_room,auth.uid(),trim(p_body)) returning id into new_id;
 perform hrd_demo.touch(p_room);return new_id;
end;
$$;
create or replace function public.hrd_demo_vote(p_room uuid,p_question uuid)
returns void language plpgsql security definer set search_path='' as $$
begin
 perform hrd_demo.require_member(p_room,true);
 if not exists(select 1 from hrd_demo.questions where id=p_question and room_id=p_room) then raise exception '질문을 찾을 수 없어요.'; end if;
 insert into hrd_demo.votes(room_id,question_id,user_id) values(p_room,p_question,auth.uid()) on conflict do nothing;
 perform hrd_demo.touch(p_room);
end;
$$;
create or replace function public.hrd_demo_respond(p_room uuid,p_kind text,p_value integer)
returns void language plpgsql security definer set search_path='' as $$
begin
 perform hrd_demo.require_member(p_room,true);
 insert into hrd_demo.responses(room_id,user_id,kind,value) values(p_room,auth.uid(),p_kind,p_value)
 on conflict(room_id,user_id,kind) do update set value=excluded.value,created_at=now();
 perform hrd_demo.touch(p_room);
end;
$$;
create or replace function public.hrd_demo_answer(p_room uuid,p_question uuid,p_answer text)
returns void language plpgsql security definer set search_path='' as $$
begin
 perform hrd_demo.require_member(p_room,true);
 if not exists(select 1 from hrd_demo.rooms where id=p_room and owner_id=auth.uid()) then raise exception '진행자만 답변을 작성할 수 있어요.'; end if;
 update hrd_demo.questions set answer=trim(p_answer) where id=p_question and room_id=p_room;
 if not found then raise exception '질문을 찾을 수 없어요.'; end if;
 perform hrd_demo.touch(p_room);
end;
$$;
create or replace function public.hrd_demo_close(p_room uuid)
returns void language plpgsql security definer set search_path='' as $$
begin
 perform hrd_demo.require_member(p_room);
 if not exists(select 1 from hrd_demo.rooms where id=p_room and owner_id=auth.uid()) then raise exception '진행자만 응답을 마칠 수 있어요.'; end if;
 update hrd_demo.rooms set is_open=false where id=p_room;
 perform hrd_demo.touch(p_room);
end;
$$;

revoke all on all functions in schema hrd_demo from public,anon,authenticated;
revoke all on function public.hrd_demo_is_member(uuid),public.hrd_demo_create(text,text),public.hrd_demo_join(text,text),
 public.hrd_demo_snapshot(uuid),public.hrd_demo_post(uuid,text),public.hrd_demo_vote(uuid,uuid),
 public.hrd_demo_respond(uuid,text,integer),public.hrd_demo_answer(uuid,uuid,text),public.hrd_demo_close(uuid) from public,anon;
grant execute on function public.hrd_demo_is_member(uuid),public.hrd_demo_create(text,text),public.hrd_demo_join(text,text),
 public.hrd_demo_snapshot(uuid),public.hrd_demo_post(uuid,text),public.hrd_demo_vote(uuid,uuid),
 public.hrd_demo_respond(uuid,text,integer),public.hrd_demo_answer(uuid,uuid,text),public.hrd_demo_close(uuid) to authenticated;

do $$ begin
 if not exists(select 1 from pg_publication_tables where pubname='supabase_realtime' and schemaname='public' and tablename='hrd_demo_events') then
  alter publication supabase_realtime add table public.hrd_demo_events;
 end if;
end $$;
commit;
