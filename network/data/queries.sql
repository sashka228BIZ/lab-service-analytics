-- Заявки по убыванию приоритета
SELECT description, priority FROM maintenance_request ORDER BY CASE priority WHEN 'critical' THEN 1 WHEN 'high' THEN 2 WHEN 'medium' THEN 3 ELSE 4 END;
-- Число заявок каждого статуса
SELECT status, COUNT(*) FROM maintenance_request GROUP BY status;
-- Оборудование без открытых заявок
SELECT name FROM equipment e WHERE NOT EXISTS (SELECT 1 FROM maintenance_request r WHERE r.equipment_id=e.id AND r.status IN ('new','in_progress'));
-- Самые проблемные по количеству обращений
SELECT e.name, COUNT(r.id) AS total FROM equipment e LEFT JOIN maintenance_request r ON r.equipment_id=e.id GROUP BY e.id ORDER BY total DESC;
