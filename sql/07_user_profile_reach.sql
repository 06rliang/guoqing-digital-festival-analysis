-- 07 达标用户画像
-- 目的：对比「参与画像」与「达标画像」是否同构，判断是哪类人群完成了最终转化

DROP TABLE IF EXISTS online_activity_reach_detail_wide;
CREATE TABLE online_activity_reach_detail_wide AS
SELECT
    a.app, a.aid, b.name, b.online_day, b.offline_day,
    a.userid, a.reach_day,
    c.create_period, c.platform, c.age_new, c.gender, c.city_line
FROM online_activity_reach_detail AS a
LEFT JOIN (
    SELECT aid, name, online_day, offline_day FROM online_activity_setting
) AS b ON a.aid = b.aid
LEFT JOIN (
    SELECT userid, app, createday, create_period, age_new, gender, city_line,
           cur_using_devicesource, platform
    FROM app_user_info
) AS c ON a.userid = c.userid;

SELECT
    create_period, city_line, age_new, gender, platform,
    COUNT(DISTINCT userid) AS reach_user_cnt
FROM online_activity_reach_detail_wide
WHERE aid = '10001'
  AND reach_day >= online_day
  AND reach_day <= offline_day
GROUP BY create_period, city_line, age_new, gender, platform;
