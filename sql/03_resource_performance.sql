-- 03 各资源位的曝光、点击与点击率
-- 目的：定位「高曝光、低点击」的资源位，为投放预算重新分配提供依据
-- 口径提示：按资源位分别去重，同一用户可被多个资源位触达，
--           因此各行曝光相加会大于整体去重曝光（25842 > 22572），对外解释时需说明

SELECT
    res_location,
    COUNT(DISTINCT CASE WHEN click_or_expose = 'click'  THEN userid END) AS click_user_cnt,
    COUNT(DISTINCT CASE WHEN click_or_expose = 'expose' THEN userid END) AS expose_user_cnt,
    COUNT(DISTINCT CASE WHEN click_or_expose = 'click'  THEN userid END)
      / COUNT(DISTINCT CASE WHEN click_or_expose = 'expose' THEN userid END) AS click_rate
FROM online_activity_resource_detail
WHERE target_url = 'https://api-online/bee/template/activity/10001'
GROUP BY res_location
ORDER BY expose_user_cnt DESC;
