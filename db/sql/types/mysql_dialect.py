from sqlalchemy.dialects.mysql import BIGINT, INTEGER

UNSIGNED_INTEGER = INTEGER(unsigned=True)
UNSIGNED_BIGINT = BIGINT(unsigned=True)

MYSQL_ID = UNSIGNED_BIGINT
