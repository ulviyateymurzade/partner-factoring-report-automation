-- name: Partnyorlar
SELECT p.partner_name, p.category,
       COUNT(DISTINCT c.contract_id) AS contracts,
       ROUND(SUM(s.amount), 2) AS due_amount,
       ROUND(SUM(CASE WHEN s.paid_date IS NOT NULL THEN s.amount ELSE 0 END), 2) AS collected
FROM schedule s
JOIN contracts c ON c.contract_id = s.contract_id
JOIN partners p ON p.partner_id = c.partner_id
WHERE s.due_date <= '2026-11-30'
GROUP BY p.partner_name, p.category
ORDER BY p.partner_name;

-- name: Aylıq satış
SELECT substr(start_date, 1, 7) AS month,
       COUNT(*) AS contracts,
       COUNT(DISTINCT customer_id) AS customers,
       ROUND(SUM(amount), 2) AS sales
FROM contracts
GROUP BY 1 ORDER BY 1;

-- name: Kohort
-- Müqavilənin başladığı aya görə ödənilməmiş hissə
SELECT substr(c.start_date, 1, 7) AS cohort,
       ROUND(SUM(s.amount), 2) AS due_amount,
       ROUND(100.0 * SUM(CASE WHEN s.paid_date IS NULL THEN s.amount ELSE 0 END)
             / SUM(s.amount), 2) AS unpaid_pct
FROM contracts c
JOIN schedule s ON s.contract_id = c.contract_id
WHERE s.due_date <= '2026-11-30'
GROUP BY 1 ORDER BY 1;

-- name: Təkrar müştərilər
SELECT CASE WHEN n = 1 THEN '1 müqavilə' ELSE '2+ müqavilə' END AS segment,
       COUNT(*) AS customers,
       ROUND(SUM(total), 2) AS sales
FROM (SELECT customer_id, COUNT(*) AS n, SUM(amount) AS total
      FROM contracts GROUP BY customer_id) t
GROUP BY 1;
