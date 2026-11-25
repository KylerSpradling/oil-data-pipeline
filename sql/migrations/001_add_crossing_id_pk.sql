ALTER TABLE tgt_crossings
ALTER COLUMN crossing_id BIGINT NOT NULL;


ALTER TABLE tgt_crossings
ADD CONSTRAINT PK_tgt_crossings PRIMARY KEY (crossing_id)