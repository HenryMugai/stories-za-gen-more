CREATE DATABASE IF NOT EXISTS kibao_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE kibao_db;


CREATE TABLE admin_users (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    username       VARCHAR(100)  NOT NULL UNIQUE,
    email          VARCHAR(255)  NOT NULL UNIQUE,
    password_hash  VARCHAR(255)  NOT NULL,
    role           ENUM('superadmin', 'admin', 'viewer') DEFAULT 'admin',
    is_active      BOOLEAN       DEFAULT TRUE,
    last_login     DATETIME,
    created_at     DATETIME      DEFAULT CURRENT_TIMESTAMP,
    updated_at     DATETIME      DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);


CREATE TABLE campaigns (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    name           VARCHAR(255)  NOT NULL,
    description    TEXT,
    start_date     DATE,
    end_date       DATE,
    is_active      BOOLEAN       DEFAULT TRUE,
    created_by     INT,
    created_at     DATETIME      DEFAULT CURRENT_TIMESTAMP,
    updated_at     DATETIME      DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by) REFERENCES admin_users(id) ON DELETE SET NULL
);


CREATE TABLE batches (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    campaign_id    INT,
    batch_code     VARCHAR(100)  NOT NULL UNIQUE,
    label          VARCHAR(255),
    region         VARCHAR(100),
    total_qr_codes INT           DEFAULT 0,
    is_active      BOOLEAN       DEFAULT TRUE,
    created_at     DATETIME      DEFAULT CURRENT_TIMESTAMP,
    updated_at     DATETIME      DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (campaign_id) REFERENCES campaigns(id) ON DELETE SET NULL
);


CREATE TABLE qr_codes (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    batch_id       INT,
    unique_token   VARCHAR(255)  NOT NULL UNIQUE,
    qr_image_path  VARCHAR(500),
    scan_count     INT           DEFAULT 0,
    is_active      BOOLEAN       DEFAULT TRUE,
    created_at     DATETIME      DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (batch_id) REFERENCES batches(id) ON DELETE CASCADE
);


CREATE TABLE scans (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    qr_code_id     INT,
    ip_address     VARCHAR(45),
    user_agent     TEXT,
    device_type    ENUM('mobile', 'tablet', 'desktop', 'unknown') DEFAULT 'unknown',
    country        VARCHAR(100),
    city           VARCHAR(100),
    scanned_at     DATETIME      DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (qr_code_id) REFERENCES qr_codes(id) ON DELETE CASCADE
);


CREATE TABLE user_sessions (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    scan_id        INT,
    session_token  VARCHAR(255)  NOT NULL UNIQUE,
    status         ENUM('started', 'in_progress', 'completed', 'abandoned') DEFAULT 'started',
    started_at     DATETIME      DEFAULT CURRENT_TIMESTAMP,
    completed_at   DATETIME,
    expires_at     DATETIME,
    FOREIGN KEY (scan_id) REFERENCES scans(id) ON DELETE CASCADE
);


CREATE TABLE questions (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    campaign_id    INT,
    question_text  TEXT          NOT NULL,
    question_type  ENUM('text', 'multiple_choice', 'rating', 'boolean') DEFAULT 'text',
    options        JSON,                          -- for multiple choice options
    is_required    BOOLEAN       DEFAULT TRUE,
    order_index    INT           DEFAULT 0,
    is_active      BOOLEAN       DEFAULT TRUE,
    created_at     DATETIME      DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (campaign_id) REFERENCES campaigns(id) ON DELETE CASCADE
);


CREATE TABLE submissions (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    session_id     INT           NOT NULL,
    display_name   VARCHAR(255),
    age_verified   BOOLEAN       DEFAULT FALSE,
    created_at     DATETIME      DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES user_sessions(id) ON DELETE CASCADE
);


CREATE TABLE answers (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    submission_id  INT           NOT NULL,
    question_id    INT           NOT NULL,
    answer_text    TEXT,
    created_at     DATETIME      DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (submission_id) REFERENCES submissions(id) ON DELETE CASCADE,
    FOREIGN KEY (question_id)   REFERENCES questions(id)   ON DELETE CASCADE
);


CREATE TABLE stories (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    submission_id  INT           NOT NULL,
    story_text     TEXT          NOT NULL,
    word_count     INT           DEFAULT 0,
    is_flagged     BOOLEAN       DEFAULT FALSE,
    is_approved    BOOLEAN       DEFAULT FALSE,
    reviewed_by    INT,
    reviewed_at    DATETIME,
    created_at     DATETIME      DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (submission_id) REFERENCES submissions(id)  ON DELETE CASCADE,
    FOREIGN KEY (reviewed_by)   REFERENCES admin_users(id)  ON DELETE SET NULL
);


CREATE TABLE photos (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    submission_id  INT           NOT NULL,
    file_path      VARCHAR(500)  NOT NULL,
    file_size      INT,
    mime_type      VARCHAR(100),
    width          INT,
    height         INT,
    is_processed   BOOLEAN       DEFAULT FALSE,
    uploaded_at    DATETIME      DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (submission_id) REFERENCES submissions(id) ON DELETE CASCADE
);


CREATE TABLE story_cards (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    submission_id  INT           NOT NULL,
    card_image_path VARCHAR(500),
    template_used  VARCHAR(100),
    download_count INT           DEFAULT 0,
    share_count    INT           DEFAULT 0,
    generated_at   DATETIME      DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (submission_id) REFERENCES submissions(id) ON DELETE CASCADE
);


CREATE TABLE analytics_events (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    session_id     INT,
    event_type     VARCHAR(100)  NOT NULL,
    -- event types: qr_scan | page_view | form_start | question_answered
    --              story_written | photo_taken | card_generated
    --              card_downloaded | card_shared | session_abandoned
    event_data     JSON,
    page           VARCHAR(255),
    created_at     DATETIME      DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES user_sessions(id) ON DELETE SET NULL
);


CREATE INDEX idx_scans_qr_code        ON scans(qr_code_id);
CREATE INDEX idx_scans_scanned_at     ON scans(scanned_at);
CREATE INDEX idx_sessions_token       ON user_sessions(session_token);
CREATE INDEX idx_sessions_status      ON user_sessions(status);
CREATE INDEX idx_submissions_session  ON submissions(session_id);
CREATE INDEX idx_stories_approved     ON stories(is_approved);
CREATE INDEX idx_analytics_event_type ON analytics_events(event_type);
CREATE INDEX idx_analytics_created_at ON analytics_events(created_at);
CREATE INDEX idx_qr_codes_token       ON qr_codes(unique_token);