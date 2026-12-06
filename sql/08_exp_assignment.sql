-- 08 实验分流：user_id 哈希分桶
-- 目的：把进入活动页的用户按 50:50 随机分到对照组 A / 实验组 B，同一用户在实验期内固定组
-- 注意：
--   1) 须保证同一 userid 的哈希结果稳定（同一函数、同一盐值），否则会跨组污染；
--   2) userid 为空/异常的记录应先剔除并单独盘点，不要默认落入某一组；
--   3) 分桶只是「随机」，不保证两组在各特征上均衡——上线前还需 SRM 校验与 AA 实验（见 docs/02 §2.6 与本文档附加说明）

SELECT
    userid,
    CASE
        WHEN MOD(ABS(HASH(userid)), 100) < 50 THEN 'A_control'
        ELSE 'B_treatment'
    END AS exp_group
FROM (
    -- 实验对象：点击进入活动页的用户
    SELECT DISTINCT userid
    FROM online_activity_resource_detail
    WHERE click_or_expose = 'click'
      AND target_url = 'https://api-online/bee/template/activity/10001'
      AND userid IS NOT NULL
) t;

-- 分组人数核对（应接近 1:1）
-- SELECT exp_group, COUNT(1) FROM (<上方查询>) GROUP BY exp_group;
