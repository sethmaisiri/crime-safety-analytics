-- MySQL 8.x.  Load the cleaned CSV produced by the Python pipeline.
CREATE DATABASE IF NOT EXISTS crime_safety CHARACTER SET utf8mb4;
USE crime_safety;

DROP TABLE IF EXISTS incidents;
CREATE TABLE incidents (
    incident_id   BIGINT       NOT NULL PRIMARY KEY,
    year          SMALLINT     NOT NULL,
    occurred_date DATE         NULL,          -- NULL for "sensitive" incidents (year only)
    month         TINYINT      NULL,
    day_of_week   VARCHAR(10)  NULL,
    shift         VARCHAR(30)  NULL,
    offense_code  VARCHAR(10)  NOT NULL,
    offense       VARCHAR(80)  NOT NULL,
    offense_type  VARCHAR(60)  NOT NULL,
    category      VARCHAR(40)  NOT NULL,
    ward          VARCHAR(5)   NULL,
    block_code    VARCHAR(20)  NULL,
    date_known    VARCHAR(5)   NOT NULL,      -- 'True' / 'False' as written by pandas
    INDEX idx_year (year),
    INDEX idx_offense_type (offense_type),
    INDEX idx_ward (ward)
);

-- Needs:  SET GLOBAL local_infile = 1;  and the client started with --local-infile=1
-- Run from the project root so the relative path resolves.
LOAD DATA LOCAL INFILE 'data/processed/incidents_clean.csv'
INTO TABLE incidents
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(incident_id, year, @occurred_date, @month, @day_of_week, @shift, offense_code, offense, offense_type, category,
 @ward, @block_code, date_known)
SET occurred_date = NULLIF(@occurred_date, ''),
    month         = NULLIF(@month, ''),
    day_of_week   = NULLIF(@day_of_week, ''),
    shift         = NULLIF(@shift, ''),
    ward          = NULLIF(@ward, ''),
    block_code    = NULLIF(@block_code, '');
