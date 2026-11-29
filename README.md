# qcmz-data · 青川觅址数据仓库

这个仓库只放两样东西：**数据文件**和**校验脚本**。App 启动时会来读。

## 文件说明

| 文件 | 作用 |
|---|---|
| `provinces.json` | 30 省原始指标（绿电占比、电价、GDP、用电） |
| `policies.json` | 11 条政策（板块、标签、要点、原文链接） |
| `scripts/check_policies.py` | 校验 `policies.json` 格式，改完自动跑 |
| `.github/workflows/check-policies.yml` | 提交后自动执行上面的校验 |

---

## 一、新增一条政策（在网页上做）

**第 1 步：打开文件**

浏览器打开仓库 → 点 `policies.json` → 右上角铅笔图标（Edit this file）。

**第 2 步：找到数组结尾**

文件最后是 `]` 和 `}`，政策数组里每一条之间用逗号分隔。**在最后一条政策的 `}` 后面加一个英文逗号**，然后粘贴新条目。

**第 3 步：粘贴模板，改 6 处**

```json
  {
    "id": "p_new_01",
    "title": "文件全称，不含书名号",
    "issuer": "发文机关，多个用中文顿号分隔",
    "date": "2026-01-01",
    "effectiveDate": "2026-01-01",
    "type": "compliance",
    "category": "carbon-green",
    "tags": [
      { "label": "碳排放政策", "type": "neutral" },
      { "label": "运营成本影响", "type": "risk" }
    ],
    "summary": "两三句话：这是什么文件、管什么事、对选址有什么影响。",
    "keyPoints": [
      {
        "title": "要点小标题（6—10字）",
        "content": "这个要点讲了什么，尽量写清楚数字和条件。",
        "example": "可选，一句具体例子。"
      }
    ],
    "fullText": "【文件原文要点】\n一、……\n二、……\n\n文件编号：……\n发布机关：……\n发布日期：……\n原文链接：https://……",
    "affectedProvinces": ["neimenggu", "xinjiang"],
    "impact": "mixed"
  }
```

**改动清单（只改这几个，别动结构）**

| 字段 | 填什么 | 可选值 |
|---|---|---|
| `id` | 唯一标识，不要和已有的重复 | 字母数字下划线 |
| `title` / `issuer` / `date` / `effectiveDate` | 真实内容，日期必须 `YYYY-MM-DD` | — |
| `type` | 政策类别 | `electricity` `tax` `greenEnergy` `compliance` `industry` |
| `category` | 属于哪个板块 | `carbon-green` `energy-eff` `industry-dev` `intl-region` |
| `tags` | 标签，type 三选一 | `risk` `opportunity` `neutral` |
| `keyPoints` | 至少 1 条，含 title 与 content | — |
| `affectedProvinces` | 省份英文 id 数组，non-empty | 见 `provinces.json` 里的 id |
| `impact` | 影响方向 | `positive` `negative` `mixed` |

**第 4 步：改版本号**

文件顶部的 `"version": "v1.0"` 改成 `v1.1`。App 靠它判断有没有更新，**不改用户就看不到新内容**。

**第 5 步：提交**

页面往下拉，Commit changes，填一句说明（如“新增：xxx 通知”），点提交。

**第 6 步：看结果**

回到仓库首页，点顶部 **Actions** 标签：

- 绿色对勾 = 格式没问题
- 红色叉号 = 点进去看报错，会写明第几行、哪个字段有问题

---

## 二、修改已有政策

不要用肉眼找。在 `policies.json` 页面按 `Ctrl+F` 搜 `id`（例如 `p_cg1`），直接跳到那一条改字段。

## 三、最容易犯的三个错

1. **少逗号**：每条政策的 `}` 之间必须有英文逗号，最后一条后面**不能**有逗号
2. **中文引号**：所有引号必须是英文 `"`，从微信/Word 复制会带中文引号 `“”`，一贴就崩
3. **日期格式**：必须 `2026-01-01`，不能写 `2026年1月1日`

写坏了不用慌，Actions 会告诉你错在哪一行，改回来再提交就行。历史版本都在，能退回。

---

## 四、App 这边怎么生效

App 里已有两个文件配合：

- `src/data/policies.ts`：内置一份政策（断网也能用），并提供 `applyRemotePolicies()`
- `src/lib/remotePolicies.ts`：启动时拉 `policies.json`，成功就整体替换内置数据；失败就保持内置

**生效条件**：GitHub 上的 json 提交成功 → 手机上的 App 完全退出后重新打开（冷启动）。

**如果国内访问 GitHub 太慢**，把 `remotePolicies.ts` 顶部的 `OSS_URL` 填成国内对象存储地址（七牛/阿里云 OSS/腾讯 COS），它会优先走国内。
