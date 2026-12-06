-- 05 曝光与参与的相关性取数
-- 目的：为「曝光量 → 参与人数」的回归提供数据点（每小时一个点），用于反推下一期所需曝光规模
-- 用法：导出后算相关系数与回归系数（本次相关系数 0.82，回归式 y = 0.01x - 3.6798）
-- 提醒：两个序列都存在日内周期，直接做回归前应先检查自相关，结论只作规模量级参考

SELECT
    a.hourofday,
    a.expose_user_cnt,
    b.join_user_cnt
FROM (
    SELECT hour(event_time) AS hourofday,
           COUNT(DISTINCT userid) AS expose_user_cnt
    FROM online_activity_resource_detail
    WHERE click_or_expose = 'expose'
      AND target_url = 'https://api-online/bee/template/activity/10001'
      AND activeday BETWEEN '2025-09-28' AND '2025-10-11'
    GROUP BY hour(event_time)
) a
LEFT JOIN (
    SELECT hour(join_time) AS hourofday,
           COUNT(DISTINCT userid) AS join_user_cnt
    FROM online_activity_join_detail
    WHERE aid = '10001'
      AND join_day BETWEEN '2025-09-28' AND '2025-10-11'
    GROUP BY hour(join_time)
) b ON a.hourofday = b.hourofday
ORDER BY a.hourofday;
