CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    username VARCHAR(255) NOT NULL UNIQUE
);

CREATE TABLE lab_ids (
    lab_id VARCHAR(4) NOT NULL PRIMARY KEY
);

CREATE TABLE master_data_types (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(255) UNIQUE NOT NULL
);

CREATE TABLE permission_mappings (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    lab_id VARCHAR(4) NOT NULL,
    master_data_type_id BIGINT NOT NULL,
    permission_level VARCHAR(2),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (lab_id) REFERENCES lab_ids(lab_id) ON DELETE CASCADE,
    FOREIGN KEY (master_data_type_id) REFERENCES master_data_types(id) ON DELETE CASCADE,
    CONSTRAINT unique_permission UNIQUE (user_id, lab_id, master_data_type_id)
);

CREATE INDEX idx_permission_mappings_user_id ON permission_mappings(user_id);
CREATE INDEX idx_permission_mappings_lab_id ON permission_mappings(lab_id);
CREATE INDEX idx_permission_mappings_master_data_type_id ON permission_mappings(master_data_type_id);
CREATE INDEX idx_permission_mappings_permission_level ON permission_mappings(permission_level);