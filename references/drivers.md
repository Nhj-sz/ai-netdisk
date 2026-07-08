# Alist 网盘驱动配置参考

## 夸克网盘 (Quark)

| 字段 | 值 |
|------|-----|
| 驱动 | `Quark` |
| 挂载路径 | 自定义（如 `/Quark`、`/Baidu`） |
| Cookie | 浏览器登录 pan.quark.cn 后抓取 |

### Cookie 获取
1. 浏览器登录 https://pan.quark.cn
2. F12 → Application → Cookies → `https://pan.quark.cn`
3. 复制全部 cookie，拼成 `key=value; key=value; ...`
4. 关键字段：`__pus`、`__kp`、`__kps`、`__uid`、`b-user-id`

### 过期周期
约 3-14 天不等，状态变为 `token invalid, code:50051` 时需更新。

### 特殊限制
- 移动操作是异步的，API 返回 success 后需 `refresh` 才能看到结果
- 系统创建的文件夹（如"视频附件文件"）无法移动
- `remove` 会放入夸克回收站，保留约 30 天

---

## 百度网盘 (BaiduNetdisk)

| 字段 | 值 |
|------|-----|
| 驱动 | `BaiduNetdisk` |
| 挂载路径 | 自定义（如 `/Baidu`） |
| 认证 | refresh_token（Alist 后台引导授权） |

### 配置方式
1. Alist 后台 → 添加存储 → 选 BaiduNetdisk
2. 填写挂载路径 → 保存
3. Alist 会生成授权链接，用百度账号扫码授权
4. 授权后自动获取 refresh_token

### 特殊限制
- 需要百度网盘 APP 扫码授权
- 下载可能限速（取决于账号等级）

---

## 阿里云盘 (AliyundriveOpen)

| 字段 | 值 |
|------|-----|
| 驱动 | `AliyundriveOpen` |
| 挂载路径 | 自定义（如 `/Aliyun`） |
| 认证 | refresh_token（OAuth 授权） |

### 配置方式
1. Alist 后台 → 添加存储 → 选 AliyundriveOpen
2. 填写挂载路径 → 保存
3. 按提示完成 OAuth 授权
4. 获取 refresh_token

### 特殊限制
- 推荐使用 Open 驱动（而非旧版 Aliyundrive），支持官方 API
- 支持秒传、直链下载
- 部分操作可能需要阿里云盘会员

---

## 天翼云盘 (Cloud189)

| 字段 | 值 |
|------|-----|
| 驱动 | `Cloud189` |
| 挂载路径 | 自定义（如 `/Cloud189`） |
| 认证 | 用户名 + 密码 |

### 配置方式
1. Alist 后台 → 添加存储 → 选 Cloud189
2. 填写天翼云盘账号密码
3. 保存即可

### 特殊限制
- 需要关闭天翼云盘的两步验证（或使用应用密码）
- 上传速度较快，下载一般

---

## 123云盘 (123Pan)

| 字段 | 值 |
|------|-----|
| 驱动 | `123Pan` |
| 挂载路径 | 自定义（如 `/123Pan`） |
| 认证 | token（抓包获取） |

### 配置方式
1. 浏览器登录 https://www.123pan.com
2. F12 → Network → 找到 API 请求 → 获取 Authorization header 中的 token
3. Alist 后台填入 token

---

## WebDAV (Native)

| 字段 | 值 |
|------|-----|
| 驱动 | `Native`（或 `Alist V2/V3`） |
| 挂载路径 | 自定义 |
| 认证 | URL + 用户名 + 密码 |

### 用途
将其他 Alist 实例或支持 WebDAV 的服务挂载到当前 Alist。

---

## 本地存储 (Local)

| 字段 | 值 |
|------|-----|
| 驱动 | `Local` |
| 挂载路径 | 自定义 |
| 根目录 | 服务器上的实际路径 |

### 用途
将服务器本地磁盘挂载到 Alist，方便通过 WebDAV 访问。

---

## 通用注意事项

1. **挂载路径**：不要以数字开头，不要包含特殊字符
2. **顺序**：数字越小越优先显示
3. **缓存过期**：建议设为 30 分钟，太大可能导致文件列表不刷新
4. **Web 代理**：小文件建议开启，大文件建议关闭
5. **下载代理 URL**：一般留空
6. **启用签名**：公共访问建议开启
