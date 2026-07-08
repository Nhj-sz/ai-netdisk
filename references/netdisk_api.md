# Alist REST API 参考

## 认证

### 登录获取 Token
```
POST /api/auth/login
Body: {"username": "<用户名>", "password": "<密码>"}
返回: {"code": 200, "data": {"token": "<JWT_TOKEN>"}}
```

后续所有需要认证的请求都在 Header 加 `Authorization: <token>`

---

## 文件操作

### 列出目录
```
POST /api/fs/list
Header: Authorization: <token>
Body: {
  "path": "<挂载路径>",
  "page": 1,
  "per_page": 500,
  "refresh": true
}
```
- `refresh: true` — 强制刷新缓存（部分网盘操作是异步的，必须刷新才能看到最新状态）
- 返回 `data.content` 数组，每项含 `name`、`is_dir`、`size` 等

### 获取单个文件/文件夹信息
```
POST /api/fs/get
Header: Authorization: <token>
Body: {"path": "<完整路径>"}
```

### 创建文件夹
```
POST /api/fs/mkdir
Header: Authorization: <token>
Body: {"path": "<新文件夹完整路径>"}
```
- 已存在时返回"同名冲突"或 code 500，属正常行为

### 移动文件/文件夹
```
POST /api/fs/move
Header: Authorization: <token>
Body: {
  "src_dir": "<源目录>",
  "dst_dir": "<目标目录>",
  "names": ["文件1", "文件2"]
}
```
- `names` 是数组，支持批量移动
- 部分网盘（如夸克）的移动是异步的，返回 success 后需要 `refresh: true` 才能在 list 里看到结果

### 重命名（同目录改名）
```
POST /api/fs/rename
Header: Authorization: <token>
Body: {"path": "<完整旧路径>", "name": "<新名字>"}
```
- `path` 是完整旧路径
- `name` 只填新名字（不含目录路径）

### 删除
```
POST /api/fs/remove
Header: Authorization: <token>
Body: {"dir": "<所在目录>", "names": ["文件1", "文件2"]}
```
- ⚠️ 删除会将文件放入网盘回收站（非永久删除），保留约 30 天
- 删除非空文件夹会连同内容一起放入回收站

### 递归移动
```
POST /api/fs/recursive_move
Header: Authorization: <token>
Body: {"src_dir": "<源目录>", "dst_dir": "<目标目录>", "names": ["文件夹名"]}
```

### 复制
```
POST /api/fs/copy
Header: Authorization: <token>
Body: {"src_dir": "<源目录>", "dst_dir": "<目标目录>", "names": ["文件名"]}
```

---

## 存储管理

### 获取存储列表
```
GET /api/admin/storage/list
Header: Authorization: <token>
```
返回 `data.content` 数组，每项含：
- `id` — 存储 ID
- `mount_path` — 挂载路径
- `driver` — 驱动名（Quark、BaiduNetdisk 等）
- `status` — 状态（`work` = 正常）
- `addition` — JSON 字符串，含 cookie/token 等认证配置

### 更新存储配置
```
POST /api/admin/storage/update
Header: Authorization: <token>
Body: <完整存储对象>
```
- 需要传完整的存储对象（从 list 获取后修改再提交）
- `addition` 是 JSON 字符串，不是对象

### 创建存储
```
POST /api/admin/storage/create
Header: Authorization: <token>
Body: <存储对象>
```

### 启用/禁用存储
```
POST /api/admin/storage/enable?id=<存储ID>
POST /api/admin/storage/disable?id=<存储ID>
Header: Authorization: <token>
```

---

## 常见状态与错误码

| 状态/错误 | 含义 | 处理 |
|-----------|------|------|
| `work` | 正常工作 | — |
| `token invalid` | 认证过期 | 更新 Cookie/Token |
| `failed to get src object: object not found` | 源文件不存在 | 确认文件名是否正确 |
| `不支持移动系统创建文件夹` | 网盘系统文件夹 | 无法移动，保持原样 |
| `bad file name` | 文件名格式问题 | 检查特殊字符 |
| `file is doloading[同名冲突]` | 目标已存在同名文件 | 先删除或重命名目标 |
| `failed to get dst dir: object not found` | 目标目录不存在 | 先创建目标目录 |

---

## 批量操作注意事项

1. **每批不超过 10-20 项**，每批间隔 0.3-1 秒，避免 API 超时
2. **异步移动**：部分网盘 move 返回 success 后需等待 + refresh
3. **文件名编码**：`ls` 输出可能将末尾空格编码为 `%20`，实际文件名不含
4. **JSON 编码**：Python 中用 `ensure_ascii=False` 避免 Unicode 问题
5. **超时设置**：单次请求 timeout 建议 120 秒
6. **重试机制**：偶发的 `EOF` / `connection reset` 错误可重试 2-3 次
7. **删除前确认**：删除非空文件夹前，务必确认内容已全部移出，否则未移出的文件会一起进回收站
