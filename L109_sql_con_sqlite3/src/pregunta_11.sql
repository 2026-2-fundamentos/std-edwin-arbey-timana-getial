SELECT strftime('%Y', c14) AS YEAR, COUNT(*) AS CANT
FROM tbl1
WHERE strftime('%Y', c14) = '2018'
GROUP BY YEAR;