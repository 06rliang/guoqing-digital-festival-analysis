-- 01 整体漏斗与目标达成
-- 目的：算清「曝光 → 点击 → 参与 → 达标」四段人数与相邻转化率，对照活动目标判断是否达成
-- 口径：各环节均按去重用户数 (userid)；活动统一用 target_url / aid 锁定为本次大促

-- ① 曝光与点击（资源位推广表）
SELECT
    COUNT(DISTINCT CASE WHEN click_or_expose = 'expose' THEN userid END) AS expose_user_cnt,
    COUNT(DISTINCT CASE WHEN click_or_expose = 'click'  THEN userid END) AS click_user_cnt
FROM online_activity_resource_detail
WHERE target_url = 'https://api-online/bee/template/activity/10001';
-- 输出：expose 22572 / click 1907

-- ② 活动参与（领券即参与）
SELECT COUNT(DISTINCT userid) AS join_user_cnt
FROM online_activity_join_detail
WHERE aid = '10001';
-- 输出：489

-- ③ 活动达标（完成指定任务）
SELECT COUNT(DISTINCT userid) AS reach_user_cnt
FROM online_activity_reach_detail
WHERE aid = '10001';
-- 输出：396

-- 说明：四段人数分别来自三张表，先各自算准，再在 BI / Python 里算相邻转化率：
--   曝光→点击  1907  / 22572 ≈ 8%
--   点击→参与   489  /  1907 ≈ 26%
--   参与→达标   396  /   489 ≈ 81%
