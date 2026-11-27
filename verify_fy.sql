SET NOCOUNT ON;
SELECT CASE WHEN MONTH(h.OrderDate) >= 7 THEN YEAR(h.OrderDate) + 1 ELSE YEAR(h.OrderDate) END AS fiscal_year, CAST(SUM(d.LineTotal) AS decimal(18,4)) AS net_sales
FROM AdventureWorks2022.Sales.SalesOrderHeader h JOIN AdventureWorks2022.Sales.SalesOrderDetail d ON d.SalesOrderID = h.SalesOrderID
GROUP BY CASE WHEN MONTH(h.OrderDate) >= 7 THEN YEAR(h.OrderDate) + 1 ELSE YEAR(h.OrderDate) END ORDER BY 1;
SELECT CAST(SUM(d.LineTotal) AS decimal(18,4)) AS ytd_jul_dec_2013 FROM AdventureWorks2022.Sales.SalesOrderHeader h JOIN AdventureWorks2022.Sales.SalesOrderDetail d ON d.SalesOrderID = h.SalesOrderID WHERE h.OrderDate >= '2013-07-01' AND h.OrderDate < '2014-01-01';
SELECT CAST(SUM(d.LineTotal) / 3.0 AS decimal(18,4)) AS rolling_3m_jun_2014 FROM AdventureWorks2022.Sales.SalesOrderHeader h JOIN AdventureWorks2022.Sales.SalesOrderDetail d ON d.SalesOrderID = h.SalesOrderID WHERE h.OrderDate >= '2014-04-01' AND h.OrderDate < '2014-07-01';
