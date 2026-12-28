USE dataflow_analytics;

-- 1. Visão geral da tabela
SELECT
      COUNT(*) AS total_movies,
      COUNT(DISTINCT id) AS unique_movies,
      MIN(release_date) AS first_release,
      MAX(release_date) AS last_release
FROM movies;

-- 2. Filmes mais populares
SELECT
      id,
      title,
      release_date,
      popularity,
      vote_average
FROM movies
ORDER BY popularity DESC
LIMIT 10;

-- 3. Quantidade de filmes por idioma
SELECT
      original_language,
      COUNT(*) AS total_movies,
      ROUND(AVG(vote_average), 2) AS average_rating
FROM movies
GROUP BY original_language
ORDER BY total_movies DESC;

-- 4. Idiomas com pelo menos dois filmes
SELECT
      original_language,
      COUNT(*) AS total_movies
FROM movies
GROUP BY original_language
HAVING COUNT(*) >= 2
ORDER BY total_movies DESC;

-- 5. Quantidade de filmes por ano de lançamento
SELECT
      YEAR(release_date) AS release_year,
      COUNT(*) AS total_movies
FROM movies
WHERE release_date IS NOT NULL
GROUP BY YEAR(release_date)
ORDER BY release_year DESC;

-- 6. Filmes com avaliação acima da média geral
SELECT
      title,
      vote_average
FROM movies
WHERE vote_average > (
      SELECT AVG(vote_average)
      FROM movies
)
ORDER BY vote_average DESC;

-- 7. Relacionar filmes com seus gêneros
SELECT
      m.id,
      m.title,
      g.genre_id
FROM movies AS mais
JOIN JSON_TABLE(
      m.genre_ids,
      '$[*]' COLUMNS (
            genre_id INT PATH '$'
      )
) AS g ON TRUE
ORDER BY m.title;

-- 8. Quantidade de filmes por gênero
SELECT
      g.genre_id,
      COUNT(DISTINCT m.id) AS total_movies,
      ROUND(AVG(m.vote_average), 2) AS average_rating
FROM movies AS m 
JOIN JSON_TABLE(
      m.genre_ids,
      '$[*]' COLUMNS (
            genre_id INT PATH '$'
      )
) AS g ON TRUE
GROUP BY g.genre_id
ORDER BY total_movies DESC;

-- 9. Verificar valores ausentes
SELECT
      COUNT(*) AS total_movies,
      SUM(title IS NULL) AS missing_titles,
      SUM(overview IS NULL) AS missing_overviews,
      SUM(release_date is NULL) as missing_release_dates,
      SUM(vote_average IS NULL) AS missing_ratings
FROM movies;

-- 10. View: relacionamento entre filmes e gêneros
CREATE OR REPLACE VIEW vw_movie_genres AS
SELECT
    m.id AS movie_id,
    m.title,
    g.genre_id,
    m.vote_average
FROM movies AS m
JOIN JSON_TABLE(
    COALESCE(m.genre_ids, JSON_ARRAY()),
    '$[*]' COLUMNS (
        genre_id INT PATH '$'
    )
) AS g ON TRUE;

-- Consultar filmes e seus gêneros
SELECT *
FROM vw_movie_genres
ORDER BY title
LIMIT 20;


-- 11. View: indicadores de filmes por gênero
CREATE OR REPLACE VIEW vw_genre_analytics AS
SELECT
    genre_id,
    COUNT(DISTINCT movie_id) AS total_movies,
    ROUND(AVG(vote_average), 2) AS average_rating
FROM vw_movie_genres
GROUP BY genre_id;

-- Consultar os indicadores por gênero
SELECT
    genre_id,
    total_movies,
    average_rating
FROM vw_genre_analytics
ORDER BY total_movies DESC;