-- 04 时段维度：曝光/点击/参与的时间分布
-- 目的：找出曝光高峰与点击效率高峰是否错位，给出「什么时候投、投什么位置」的结论

-- ① 各时段曝光、点击与点击率
SELECT
    hour(event_time) AS event_hour,
    COUNT(DISTINCT CASE WHEN click_or_expose = 'click'  THEN userid END) AS click_user_cnt,
    COUNT(DISTINCT CASE WHEN click_or_expose = 'expose' THEN userid END) AS expose_user_cnt,
    COUNT(DISTINCT CASE WHEN click_or_expose = 'click'  THEN userid END)
      / COUNT(DISTINCT CASE WHEN click_or_expose = 'expose' THEN userid END) AS click_rate
FROM online_activity_resource_detail
WHERE target_url = 'https://api-online/bee/template/activity/10001'
GROUP BY hour(event_time)
ORDER BY event_hour;

-- ② 用户参与的时刻分布（看参与行为是否与曝光/点击同频）
SELECT
    hour(join_time) AS join_hour,
    COUNT(DISTINCT userid) AS join_user_cnt
FROM online_activity_join_detail
WHERE aid = '10001'
  AND join_day BETWEEN '2025-09-28' AND '2025-10-11'
GROUP BY hour(join_time)
ORDER BY join_hour;
