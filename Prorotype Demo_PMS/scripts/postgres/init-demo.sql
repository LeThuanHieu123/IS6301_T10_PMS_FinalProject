\getenv app_password PMS_DB_PASSWORD

CREATE ROLE pms_app LOGIN PASSWORD :'app_password';
CREATE DATABASE pms_proto OWNER pms_app;
CREATE DATABASE pms_review OWNER pms_app;
CREATE DATABASE pms_test OWNER pms_app;
