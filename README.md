# Alist + RaiDrive 网盘挂载管理

通过 [Alist](https://github.com/alist-org/alist) + [RaiDrive](https://www.raidrive.com/) 将网盘（夸克/百度/阿里/天翼等）挂载为本地磁盘，并支持批量文件整理。

这是一个 AI 助手 Skill，安装后会为 AI 助手提供网盘挂载与管理的完整工作流知识。

## 功能

- 🐳 Docker 一键部署 Alist
- 📁 支持夸克/百度/阿里/天翼等多种网盘驱动
- 🔄 Cookie/Token 获取与自动更新
- 💾 RaiDrive WebDAV 挂载为本地磁盘
- 📂 网盘文件批量整理（分类/重命名/移动/去重）

## 结构

```
alist-quark-mount/
├── SKILL.md                      # 主文档：5个工作流
├── scripts/
│   └── update_cookie.py          # 通用 Cookie 更新脚本
└── references/
    ├── alist_api.md              # Alist REST API 完整参考
    └── drivers.md                # 各网盘驱动配置说明
```

## 使用

安装后，AI 助手会在用户提到"连接网盘"、"Alist"、"RaiDrive"等关键词时自动加载本 Skill。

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
