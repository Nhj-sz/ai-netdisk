#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
通用 Alist Cookie 更新脚本

用法:
  python update_cookie.py --alist-url http://127.0.0.1:5244 \
                          --username admin \
                          --password <密码> \
                          --driver Quark \
                          --cookie-file cookie.txt

支持所有基于 Cookie 认证的 Alist 网盘驱动（Quark、123Pan 等）。
对于基于 token/refresh_token 的驱动（百度、阿里），请在 Alist 后台手动授权。

参数:
  --alist-url    Alist 服务地址（默认 http://127.0.0.1:5244）
  --username     Alist 管理员用户名（默认 admin）
  --password     Alist 管理员密码（必填）
  --driver       网盘驱动名（如 Quark、123Pan），不指定则列出所有存储
  --cookie-file  Cookie 文件路径（纯文本，内容为 key=value; key=value; ...）
  --mount-path   只更新指定挂载路径的存储（可选，如 /MyDrive）
"""
import argparse
import json
import sys
import urllib.request
import urllib.error


def api_request(base_url, method, path, data=None, headers=None, timeout=60):
    """发送 Alist API 请求"""
    url = f"{base_url.rstrip('/')}{path}"
    h = {"Content-Type": "application/json"}
    if headers:
        h.update(headers)
    body = json.dumps(data, ensure_ascii=False).encode("utf-8") if data else None
    req = urllib.request.Request(url, data=body, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return {"code": e.code, "message": f"HTTP {e.code}: {e.read().decode('utf-8', errors='replace')}"}
    except urllib.error.URLError as e:
        return {"code": -1, "message": f"连接失败: {e.reason}"}


def login(base_url, username, password):
    """登录 Alist，返回 JWT token"""
    result = api_request(base_url, "POST", "/api/auth/login",
                         {"username": username, "password": password})
    if result.get("code") != 200:
        print(f"[ERROR] 登录失败: {result.get('message')}")
        sys.exit(1)
    token = result["data"]["token"]
    print(f"[OK] 登录成功")
    return token


def list_storages(base_url, token):
    """获取所有存储列表"""
    result = api_request(base_url, "GET", "/api/admin/storage/list",
                         headers={"Authorization": token})
    if result.get("code") != 200:
        print(f"[ERROR] 获取存储列表失败: {result.get('message')}")
        sys.exit(1)
    return result["data"]["content"]


def find_storage(storages, driver=None, mount_path=None):
    """查找匹配的存储"""
    matches = []
    for s in storages:
        if driver and s.get("driver") != driver:
            continue
        if mount_path and s.get("mount_path") != mount_path:
            continue
        matches.append(s)
    return matches


def update_storage_cookie(base_url, token, storage, new_cookie):
    """更新存储的 Cookie"""
    addition = json.loads(storage.get("addition", "{}"))
    addition["cookie"] = new_cookie
    storage["addition"] = json.dumps(addition, ensure_ascii=False)

    result = api_request(base_url, "POST", "/api/admin/storage/update",
                         storage, {"Authorization": token})
    return result


def verify_storage(base_url, token, storage_id):
    """验证存储状态"""
    result = api_request(base_url, "GET", "/api/admin/storage/list",
                         headers={"Authorization": token})
    if result.get("code") == 200:
        for s in result["data"]["content"]:
            if s["id"] == storage_id:
                return s.get("status", "unknown")
    return "unknown"


def main():
    parser = argparse.ArgumentParser(description="Alist Cookie 更新工具")
    parser.add_argument("--alist-url", default="http://127.0.0.1:5244",
                        help="Alist 服务地址")
    parser.add_argument("--username", default="admin",
                        help="Alist 管理员用户名")
    parser.add_argument("--password", required=True,
                        help="Alist 管理员密码")
    parser.add_argument("--driver", default=None,
                        help="网盘驱动名（如 Quark、123Pan）")
    parser.add_argument("--cookie-file", default=None,
                        help="Cookie 文件路径")
    parser.add_argument("--mount-path", default=None,
                        help="只更新指定挂载路径的存储")
    args = parser.parse_args()

    # 登录
    token = login(args.alist_url, args.username, args.password)

    # 获取存储列表
    storages = list_storages(args.alist_url, token)
    print(f"\n当前存储列表:")
    for s in storages:
        print(f"  ID={s['id']}  driver={s['driver']}  mount={s['mount_path']}  status={s['status']}")

    # 如果没有指定 driver，只列出存储并退出
    if not args.driver:
        print("\n未指定 --driver，请根据上方列表选择驱动后重新运行。")
        return

    # 查找匹配的存储
    matches = find_storage(storages, args.driver, args.mount_path)
    if not matches:
        print(f"\n[ERROR] 未找到 driver={args.driver} 的存储")
        sys.exit(1)
    if len(matches) > 1:
        print(f"\n[WARN] 找到 {len(matches)} 个匹配的存储，请用 --mount-path 指定:")
        for s in matches:
            print(f"  mount_path={s['mount_path']}")
        sys.exit(1)

    storage = matches[0]
    print(f"\n目标存储: id={storage['id']}  mount={storage['mount_path']}  status={storage['status']}")

    # 检查是否需要 Cookie
    addition = json.loads(storage.get("addition", "{}"))
    if "cookie" not in addition:
        print(f"[WARN] 该存储({args.driver})的 addition 中没有 cookie 字段。")
        print(f"       可能使用 token/refresh_token 认证，请在 Alist 后台手动更新。")
        sys.exit(0)

    # 读取 Cookie
    if not args.cookie_file:
        print("[ERROR] 请指定 --cookie-file")
        sys.exit(1)

    try:
        with open(args.cookie_file, "r", encoding="utf-8") as f:
            new_cookie = f.read().strip()
    except FileNotFoundError:
        print(f"[ERROR] Cookie 文件不存在: {args.cookie_file}")
        sys.exit(1)

    if not new_cookie:
        print("[ERROR] Cookie 文件为空")
        sys.exit(1)

    print(f"Cookie 长度: {len(new_cookie)} 字符")

    # 更新
    print(f"\n正在更新 Cookie...")
    result = update_storage_cookie(args.alist_url, token, storage, new_cookie)
    if result.get("code") != 200:
        print(f"[ERROR] 更新失败: {result.get('message')}")
        sys.exit(1)
    print(f"[OK] 更新成功")

    # 验证
    print(f"\n验证状态...")
    import time
    time.sleep(2)
    status = verify_storage(args.alist_url, token, storage["id"])
    if status == "work":
        print(f"[OK] 存储状态: work (正常)")
    else:
        print(f"[WARN] 存储状态: {status}")
        print(f"       可能需要等待几秒后刷新，或检查 Cookie 是否正确。")


if __name__ == "__main__":
    main()
