-- Uruchom w: Supabase Dashboard → SQL Editor → New query

-- Tabela gier
create table bingo_games (
  id          uuid default gen_random_uuid() primary key,
  name        text not null,
  items       text[] not null,
  grid_size   integer default 5,
  free_center boolean default true,
  created_at  timestamptz default now()
);

-- Tabela graczy
create table bingo_players (
  id          uuid default gen_random_uuid() primary key,
  game_id     uuid references bingo_games(id) on delete cascade,
  name        text not null,
  grid_order  integer[] not null,
  created_at  timestamptz default now()
);

-- Tabela zaznaczeń
create table bingo_marks (
  id          uuid default gen_random_uuid() primary key,
  game_id     uuid references bingo_games(id) on delete cascade,
  player_id   uuid references bingo_players(id) on delete cascade,
  item_index  integer not null,
  created_at  timestamptz default now(),
  unique(player_id, item_index)
);

-- Row Level Security — pozwól na wszystko (publiczna aplikacja)
alter table bingo_games   enable row level security;
alter table bingo_players enable row level security;
alter table bingo_marks   enable row level security;

create policy "public_all" on bingo_games   for all using (true) with check (true);
create policy "public_all" on bingo_players for all using (true) with check (true);
create policy "public_all" on bingo_marks   for all using (true) with check (true);
