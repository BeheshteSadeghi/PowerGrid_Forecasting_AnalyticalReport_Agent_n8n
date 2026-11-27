CREATE TABLE IF NOT EXISTS hourly_load (
    datetime timestamp PRIMARY KEY,
    actual_load double precision NOT NULL
);

CREATE TABLE IF NOT EXISTS energy_data (
    datetime timestamp PRIMARY KEY,
    biomass double precision,
    energy_storage double precision,
    fossil_gas double precision,
    fossil_oil double precision,
    hydro_pumped_storage double precision,
    hydro_run_of_river_and_poundage double precision,
    hydro_water_reservoir double precision,
    nuclear double precision,
    solar double precision,
    waste double precision,
    wind_offshore double precision,
    wind_onshore double precision
);

CREATE TABLE IF NOT EXISTS trained_models (
    trained_at timestamptz PRIMARY KEY,
    model_data text NOT NULL,
    features text[] NOT NULL
);
