-- aiseed hub database schema

CREATE TABLE makers (
  maker_id    TEXT PRIMARY KEY,
  site_url    TEXT NOT NULL UNIQUE,
  site_token  TEXT NOT NULL,
  name        TEXT NOT NULL,
  description TEXT,
  avatar_url  TEXT,
  region      TEXT,
  category    TEXT,
  language    TEXT DEFAULT 'ja',
  listing     BOOLEAN DEFAULT FALSE,
  created_at  TIMESTAMPTZ DEFAULT now(),
  updated_at  TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE products (
  id          SERIAL PRIMARY KEY,
  maker_id    TEXT REFERENCES makers(maker_id) ON DELETE CASCADE,
  product_id  TEXT NOT NULL,
  name        TEXT NOT NULL,
  description TEXT,
  price       TEXT,
  season      TEXT,
  thumbnail   TEXT,
  sort_order  INT DEFAULT 0,
  UNIQUE(maker_id, product_id)
);

CREATE TABLE events (
  id          SERIAL PRIMARY KEY,
  maker_id    TEXT REFERENCES makers(maker_id) ON DELETE CASCADE,
  title       TEXT NOT NULL,
  description TEXT,
  event_date  DATE,
  url         TEXT,
  thumbnail   TEXT,
  created_at  TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE blog_posts (
  id           SERIAL PRIMARY KEY,
  maker_id     TEXT REFERENCES makers(maker_id) ON DELETE CASCADE,
  title        TEXT NOT NULL,
  excerpt      TEXT,
  url          TEXT NOT NULL,
  thumbnail    TEXT,
  published_at TIMESTAMPTZ NOT NULL,
  created_at   TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE followers (
  follower_id   TEXT PRIMARY KEY,
  auth_provider TEXT NOT NULL,
  auth_sub      TEXT NOT NULL UNIQUE,
  display_name  TEXT,
  avatar_url    TEXT,
  device_token  TEXT,
  os_type       TEXT,
  created_at    TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE follows (
  follower_id TEXT REFERENCES followers(follower_id) ON DELETE CASCADE,
  maker_id    TEXT REFERENCES makers(maker_id) ON DELETE CASCADE,
  created_at  TIMESTAMPTZ DEFAULT now(),
  PRIMARY KEY (follower_id, maker_id)
);

CREATE TABLE pageviews (
  id         BIGSERIAL PRIMARY KEY,
  site_id    TEXT NOT NULL,
  page       TEXT NOT NULL,
  source     TEXT,
  product    TEXT,
  screen_w   INT,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX idx_pageviews_site ON pageviews(site_id, created_at DESC);

CREATE TABLE sites (
  maker_id    TEXT PRIMARY KEY REFERENCES makers(maker_id) ON DELETE CASCADE,
  follower_id TEXT NOT NULL REFERENCES followers(follower_id) ON DELETE CASCADE,
  template    TEXT NOT NULL,
  style       TEXT NOT NULL,
  color_theme TEXT NOT NULL,
  site_data   JSONB NOT NULL,
  site_url    TEXT,
  created_at  TIMESTAMPTZ DEFAULT now(),
  updated_at  TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE site_builds (
  build_id     TEXT PRIMARY KEY,
  maker_id     TEXT NOT NULL REFERENCES makers(maker_id) ON DELETE CASCADE,
  follower_id  TEXT NOT NULL REFERENCES followers(follower_id) ON DELETE CASCADE,
  status       TEXT NOT NULL DEFAULT 'building',
  site_url     TEXT,
  pages        JSONB,
  error        TEXT,
  created_at   TIMESTAMPTZ DEFAULT now(),
  completed_at TIMESTAMPTZ
);

CREATE TABLE site_images (
  image_id   TEXT PRIMARY KEY,
  maker_id   TEXT NOT NULL REFERENCES makers(maker_id) ON DELETE CASCADE,
  purpose    TEXT NOT NULL,
  url        TEXT NOT NULL,
  width      INT,
  height     INT,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE notifications (
  id          SERIAL PRIMARY KEY,
  maker_id    TEXT REFERENCES makers(maker_id) ON DELETE CASCADE,
  title       TEXT NOT NULL,
  body        TEXT,
  url         TEXT,
  thumbnail   TEXT,
  sent_at     TIMESTAMPTZ DEFAULT now()
);
