-- 02 每日漏斗趋势
-- 目的：看活动节奏（素材更换、加赠权益）对点击/参与/达标的影响，判断是否存在「前期高、中后期走弱」
-- 注意：三张表按天关联，某天无参与/达标记录时会出现 NULL，需在 BI 层补 0 再算转化率

SELECT
    a.activeday,
    a.expose_user_cnt,
    a.click_user_cnt,
    b.join_user_cnt,
    c.reach_user_cnt
FROM (
    SELECT activeday,
           COUNT(DISTINCT CASE WHEN click_or_expose = 'click'  THEN userid END) AS click_user_cnt,
           COUNT(DISTINCT CASE WHEN click_or_expose = 'expose' THEN userid END) AS expose_user_cnt,
           COUNT(DISTINCT CASE WHEN click_or_expose = 'click'  THEN userid END)
             / COUNT(DISTINCT CASE WHEN click_or_expose = 'expose' THEN userid END) AS click_rate
    FROM online_activity_resource_detail
    WHERE target_url = 'https://api-online/bee/template/activity/10001'
    GROUP BY activeday
) a
LEFT JOIN (
    SELECT join_day, COUNT(DISTINCT userid) AS join_user_cnt
    FROM online_activity_join_detail
    WHERE aid = '10001'
    GROUP BY join_day
) b ON a.activeday = b.join_day
LEFT JOIN (
    SELECT reach_day, COUNT(DISTINCT userid) AS reach_user_cnt
    FROM online_activity_reach_detail
    WHERE aid = '10001'
    GROUP BY reach_day
) c ON a.activeday = c.reach_day
ORDER BY a.activeday;
