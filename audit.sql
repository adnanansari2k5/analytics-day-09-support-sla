WITH classified AS (
 SELECT queue,
   CASE WHEN closed_hr IS NULL OR closed_hr > :cutoff THEN 1 ELSE 0 END AS pending,
   CASE WHEN min(coalesce(closed_hr,:cutoff),:cutoff) - opened_hr > 24
        THEN 1 ELSE 0 END AS late
 FROM tickets WHERE opened_hr <= :cutoff
)
SELECT queue, count(*) AS received, sum(pending) AS still_open,
       sum(late*(1-pending)) AS closed_late, sum(late*pending) AS open_overdue
FROM classified GROUP BY queue ORDER BY open_overdue DESC, queue;
