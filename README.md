# AI 网盘连接器

让 AI 助手**连接你的网盘，直接读取、检索与整理其中的文件内容**。

底层基于 [Alist](https://github.com/alist-org/alist)（Docker 容器统一管理多网盘）+ [RaiDrive](https://www.raidrive.com/) / WebDAV（挂载为本地磁盘）实现，使 AI 能像操作本地文件一样去调用网盘里的内容。

![preview](preview.svg)

## 功能

- 🤖 让 AI 助手连接并操作网盘内容（夸克/百度/阿里/天翼等）
- 📂 网盘文件批量整理：分类归档、重命名、移动、去重
- 🔄 网盘 Cookie / Token 获取与自动更新
- 💾 将网盘挂载为本地磁盘，AI 可直接读写
- 🐳 一键 Docker 部署底层网盘网关

## 结构

```
ai-netdisk/
├── SKILL.md                      # 主文档：5 个工作流
├── scripts/
│   └── update_cookie.py          # 通用网盘 Cookie 更新脚本
└── references/
    ├── netdisk_api.md            # 网盘 REST API 完整参考
    └── drivers.md                # 各网盘驱动配置说明
```

## 使用

安装后，AI 助手会在用户提到"连接网盘"、"挂载网盘"、"AI 调用网盘文件"、"网盘内容整理"等关键词时自动加载本 Skill。

### 手动使用脚本

```bash
# 更新网盘 Cookie
python scripts/update_cookie.py \
  --alist-url http://127.0.0.1:5244 \
  --username admin \
  --password <你的密码> \
  --driver Quark \
  --cookie-file cookie.txt
```

## License

MIT
