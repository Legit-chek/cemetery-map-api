-- Минимальные SQL-изменения для этапов map editor + catalog management.
-- Использовать как ориентир для нормальных миграций, а не как замену Alembic/миграционного контура.

ALTER TABLE cemeteries
ADD COLUMN IF NOT EXISTS notes text;

ALTER TABLE quarters
ADD COLUMN IF NOT EXISTS notes text;

ALTER TABLE burial_places
ADD COLUMN IF NOT EXISTS version integer NOT NULL DEFAULT 1;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint
        WHERE conname = 'uq_burial_places_scope_number'
    ) THEN
        ALTER TABLE burial_places
        ADD CONSTRAINT uq_burial_places_scope_number
        UNIQUE (cemetery_id, quarter_id, place_number);
    END IF;
END $$;
