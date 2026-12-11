-- Sex
CREATE TABLE dim_sex (
    sex_id INTEGER PRIMARY KEY,
    description VARCHAR NOT NULL
);

INSERT INTO dim_sex VALUES
    (1, 'Male'),
    (2, 'Female');

-- Education
CREATE TABLE dim_education (
    education_id INTEGER PRIMARY KEY,
    description VARCHAR NOT NULL
);

INSERT INTO dim_education VALUES
    (0, 'Unknown'),
    (1, 'Graduate school'),
    (2, 'University'),
    (3, 'High school'),
    (4, 'Other'),
    (5, 'Unknown'),
    (6, 'Unknown');

-- Marriage
CREATE TABLE dim_marriage (
    marriage_id INTEGER PRIMARY KEY,
    description VARCHAR NOT NULL
);

INSERT INTO dim_marriage VALUES
    (0, 'Unknown'),
    (1, 'Married'),
    (2, 'Single'),
    (3, 'Other');

-- Repayment status
CREATE TABLE dim_repayment_status (
    repayment_status_id INTEGER PRIMARY KEY,
    description VARCHAR NOT NULL
);

INSERT INTO dim_repayment_status VALUES
    (-2, 'Code -2 (not documented)'),
    (-1, 'Paid on time'),
    (0, 'Code 0 (not documented)'),
    (1, '1 month delay'),
    (2, '2 months delay'),
    (3, '3 months delay'),
    (4, '4 months delay'),
    (5, '5 months delay'),
    (6, '6 months delay'),
    (7, '7 months delay'),
    (8, '8 months delay'),
    (9, '9 months delay or more');

-- Default
CREATE TABLE dim_default (
    default_id INTEGER PRIMARY KEY,
    description VARCHAR NOT NULL
);

INSERT INTO dim_default VALUES
    (0, 'No default'),
    (1, 'Default');
