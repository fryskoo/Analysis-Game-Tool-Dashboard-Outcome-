CREATE TABLE player (
    player_id SERIAL PRIMARY KEY,
    game_session VARCHAR(255) NOT NULL
);


CREATE TABLE logging_IN (
    player_id SERIAL NOT NULL,
    game_name VARCHAR(255) NOT NULL,
    game_genre VARCHAR(255) NOT NULL,
    datum timestamp NOT NULL
);
