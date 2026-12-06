# 数据表字段说明（schema）

> 本文件只描述字段与口径，**不包含任何数据行**。原始数据涉及业务方，未随项目公开。
> 表名与字段名保持与分析报告一致；日期字段为脱敏值。

## 1. online_activity_resource_detail（资源位推广效果表）

大促活动在不同资源位上的曝光与点击数据，用于计算资源位曝光人数、点击人数与点击率。

| 字段 | 含义 | 备注 |
|---|---|---|
| userid | 用户 ID | 去重口径的键 |
| activeday | 行为日期 | 按天聚合用 |
| event_time | 行为时间 | 取 `hour()` 做时段分析 |
| click_or_expose | 行为类型 | `expose` ＝曝光，`click` ＝点击 |
| target_title | 投放标题 | 可区分不同活动 |
| target_url | 落地页 URL | 本项目用 `.../activity/10001` 锁定活动 |
| res_id | 资源位 ID | 具体坑位 |
| res_location | 资源位位置 | 如「首页-首页广告弹窗」 |

## 2. online_activity_join_detail（用户活动参与表）

用户参与活动或领取权益的记录。底层字段名沿用 `join`，业务上对应「活动参与」。

| 字段 | 含义 |
|---|---|
| aid | 活动 ID（本项目 10001） |
| join_day | 参与日期 |
| join_time | 参与时间 |
| userid | 用户 ID |
| app | App 标识 |

## 3. online_activity_reach_detail（用户活动达标表）

用户完成指定活动任务的记录，用于计算达标人数与参与-达标转化率。

| 字段 | 含义 |
|---|---|
| aid | 活动 ID |
| userid | 用户 ID |
| app | App 标识 |
| reach_day | 达标日期 |

## 4. app_user_active（App 用户活跃表）

用户每日在 App 上的启动/访问次数，可用于分析活动对活跃的提升。

| 字段 | 含义 |
|---|---|
| userid | 用户 ID |
| activeday | 活跃日期 |
| activenum | 当日启动次数 |
| app | App 标识 |

## 5. app_user_info（用户信息表）

用户基础属性，用于构建画像。

| 字段 | 含义 |
|---|---|
| userid | 用户 ID |
| app | App 标识 |
| createday | 注册日期 |
| create_period | 注册月份（如 2025-08），用于区分新老客 |
| age_new | 年龄段（如 [15,25]） |
| gender | 性别 |
| city_line | 城市线（如一线/二线…） |
| cur_using_devicesource | 设备来源标识 |
| platform | 平台（ios / android） |

## 6. online_activity_setting（活动配置表）

活动名称与起止时间，用于把行为数据限制在活动周期内。

| 字段 | 含义 |
|---|---|
| aid | 活动 ID |
| name | 活动名称 |
| online_day | 上线日期 |
| offline_day | 下线日期 |

## 表间关系（文字版）

```
online_activity_setting (aid, online_day, offline_day)  ← 活动主数据
        │ aid                         │ 时间窗口
        ├── online_activity_join_detail      (aid, userid, join_day)   参与
        ├── online_activity_reach_detail     (aid, userid, reach_day)  达标
        └── online_activity_resource_detail  (target_url 中含 aid)      曝光/点击
                          │ userid
                          ├── app_user_info  (用户属性)
                          └── app_user_active(用户日活跃)
```

## 口径约定

- **去重单位**：所有人数类指标均按 `userid` 去重；同一用户多次曝光/多次领券只计 1。
- **参与的判定**：领取活动权益（领券）即为参与；下单并完成任务为达标。
- **曝光与点击**：来自同一张资源位表，按 `click_or_expose` 区分，`target_url` 锁定活动。
- **分组统计的注意点**：按资源位分组去重时，各行相加会大于整体去重数（跨资源位重复触达），对外解释需说明。
