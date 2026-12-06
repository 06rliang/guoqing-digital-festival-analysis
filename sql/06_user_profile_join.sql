-- 06 参与用户画像
-- 目的：验证「进来的人是不是目标客群」，为差异化权益提供人群依据
-- 思路：先做「用户 × 活动」宽表（挂活动信息 + 用户属性），再按维度统计去重人数

-- ① 构造参与用户宽表
DROP TABLE IF EXISTS online_activity_join_detail_wide;
CREATE TABLE online_activity_join_detail_wide AS
SELECT
    a.userid, a.join_day, a.join_time, a.aid, a.app,
    b.name, b.online_day, b.offline_day,
    c.createday, c.create_period, c.city_line, c.age_new, c.gender, c.platform
FROM online_activity_join_detail AS a
LEFT JOIN (
    SELECT aid, name, online_day, offline_day FROM online_activity_setting
) AS b ON a.aid = b.aid
LEFT JOIN (
    SELECT userid, app, createday, create_period, age_new, gender, city_line,
           cur_using_devicesource, platform
    FROM app_user_info
) AS c ON a.userid = c.userid;

-- ② 各维度分布（限制在活动周期内）
SELECT
    create_period,          -- 注册时间段（新老客）
    city_line,              -- 城市线
    age_new,                -- 年龄段
    gender,                 -- 性别
    platform,               -- 设备平台
    COUNT(DISTINCT userid) AS join_user_cnt
FROM online_activity_join_detail_wide
WHERE aid = '10001'
  AND join_day >= online_day
  AND join_day <= offline_day
GROUP BY create_period, city_line, age_new, gender, platform;
