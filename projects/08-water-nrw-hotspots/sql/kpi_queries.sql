-- Project 08 KPI queries (simulated DMA data). Tables: dma_monthly_simulated, dma_attributes_simulated
-- Runs on the RAW CSV: injected duplicates and spelling variants that the Python cleaning step removes are still present here.
SELECT ROUND(100.0*SUM(nrw_m3)/SUM(system_input_m3),1) AS network_nrw_pct,
       ROUND(100.0*SUM(real_losses_m3)/SUM(system_input_m3),1) AS real_loss_pct,
       ROUND(100.0*SUM(apparent_losses_m3)/SUM(system_input_m3),1) AS apparent_loss_pct
FROM dma_monthly_simulated;

SELECT dma_id, city, ROUND(SUM(real_losses_m3)/1e3,0) AS real_losses_k_m3,
       ROUND(100.0*SUM(nrw_m3)/SUM(system_input_m3),1) AS nrw_pct
FROM dma_monthly_simulated GROUP BY dma_id, city ORDER BY real_losses_k_m3 DESC LIMIT 10;

SELECT a.dominant_pipe_material, COUNT(DISTINCT a.dma_id) AS dmas,
       ROUND(100.0*SUM(m.nrw_m3)/SUM(m.system_input_m3),1) AS nrw_pct
FROM dma_monthly_simulated m JOIN dma_attributes_simulated a USING (dma_id)
GROUP BY a.dominant_pipe_material ORDER BY nrw_pct DESC;

SELECT city, ROUND(100.0*SUM(nrw_m3)/SUM(system_input_m3),1) AS nrw_pct, SUM(burst_count) AS bursts
FROM dma_monthly_simulated GROUP BY city ORDER BY nrw_pct DESC;
