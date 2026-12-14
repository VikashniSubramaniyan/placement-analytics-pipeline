-- Clean, normalised warehouse schema
DROP TABLE IF EXISTS applications;
DROP TABLE IF EXISTS companies;
DROP TABLE IF EXISTS students;

CREATE TABLE students (
    student_id  INTEGER PRIMARY KEY,
    branch      TEXT NOT NULL,
    cgpa        REAL NOT NULL CHECK (cgpa BETWEEN 0 AND 10),
    tenth_pct   REAL NOT NULL CHECK (tenth_pct BETWEEN 0 AND 100),
    twelfth_pct REAL NOT NULL CHECK (twelfth_pct BETWEEN 0 AND 100)
);

CREATE TABLE companies (
    company_id INTEGER PRIMARY KEY,
    name       TEXT NOT NULL UNIQUE,
    sector     TEXT NOT NULL,
    category   TEXT NOT NULL,
    ctc_lpa    REAL NOT NULL
);

CREATE TABLE applications (
    application_id INTEGER PRIMARY KEY,
    student_id     INTEGER NOT NULL REFERENCES students(student_id),
    company_id     INTEGER NOT NULL REFERENCES companies(company_id),
    applied_on     DATE NOT NULL,
    status         TEXT NOT NULL CHECK (status IN ('Rejected at screening','Shortlisted','Selected'))
);

CREATE INDEX idx_app_student ON applications(student_id);
CREATE INDEX idx_app_company ON applications(company_id);
CREATE INDEX idx_app_status  ON applications(status);
