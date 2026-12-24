ALTER TABLE applications
    ADD COLUMN submitted_at TIMESTAMP NULL,
    ADD COLUMN interview_call_received_at TIMESTAMP NULL,
    ADD COLUMN outcome_updated_at TIMESTAMP NULL,
    ADD COLUMN outcome_notes TEXT NULL;
